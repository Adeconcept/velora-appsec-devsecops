from pathlib import Path
import secrets
import sqlite3

from velora import create_app


def existing_rows(db):
    return [db.execute(f"SELECT * FROM {table} ORDER BY rowid").fetchall()
            for table in ("products", "users", "sessions", "orders", "order_items")]


def test_upgrade_copy_of_milestone_5_fixture(tmp_path):
    source = tmp_path / "m5.sqlite"
    target = tmp_path / "upgrade.sqlite"
    legacy_schema = Path(__file__).with_name("fixtures") / "milestone_5_schema.sql"
    with sqlite3.connect(source) as db:
        db.executescript(legacy_schema.read_text())
    legacy_app = create_app({"TESTING": True, "DATABASE": source})
    runner = legacy_app.test_cli_runner()
    assert runner.invoke(args=["seed-demo"]).exit_code == 0
    answers = "".join((secrets.token_urlsafe(24) + "\n") * 2 for _ in range(3))
    assert runner.invoke(args=["seed-accounts"], input=answers).exit_code == 0
    assert legacy_app.test_client().get("/login").status_code == 200
    with sqlite3.connect(source) as db:
        db.execute("UPDATE users SET display_name='Edited' WHERE id=1")
        db.execute("UPDATE orders SET status='shipped' WHERE id=1")
    with sqlite3.connect(source) as db, sqlite3.connect(target) as copy:
        before = existing_rows(db)
        db.backup(copy)

    upgraded = create_app({"TESTING": True, "DATABASE": target}).test_cli_runner()
    for _ in range(2):
        assert upgraded.invoke(args=["init-db"]).exit_code == 0
        with sqlite3.connect(target) as db:
            assert existing_rows(db) == before
            assert db.execute("SELECT count(*) FROM order_transition_events").fetchone()[0] == 0
            assert db.execute("PRAGMA foreign_key_check").fetchall() == []
