import hashlib
import re
import secrets
import shutil
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, UTC
from threading import Barrier

import pytest
from werkzeug.security import check_password_hash

from velora import create_app
from velora.access import COOKIE
from velora.db import connection


@pytest.fixture(scope="module")
def seeded(tmp_path_factory):
    path = tmp_path_factory.mktemp("seed") / "catalog.sqlite"
    app = create_app({"TESTING": True, "DATABASE": path})
    passwords = {name: secrets.token_urlsafe(24) for name in ("avery", "morgan", "ops")}
    runner = app.test_cli_runner()
    for command in ("init-db", "seed-demo"):
        assert runner.invoke(args=[command]).exit_code == 0
    answers = "".join(f"{pw}\n{pw}\n" for pw in passwords.values())
    result = runner.invoke(args=["seed-accounts"], input=answers)
    assert result.exit_code == 0, result.exception
    return path, passwords


@pytest.fixture
def app(tmp_path, seeded):
    path = tmp_path / "catalog.sqlite"
    shutil.copyfile(seeded[0], path)
    return create_app({"TESTING": True, "DATABASE": path})


def csrf(response):
    return re.search(rb'name="csrf" value="([^"]+)"', response.data)[1].decode()


def sign_in(app, name, seeded):
    client = app.test_client()
    token = csrf(client.get("/login"))
    response = client.post("/login", data={"email": f"{name}@example.test", "password": seeded[1][name], "csrf": token})
    assert response.status_code == 303
    return client, csrf(client.get("/profile"))


def test_storage_and_idempotent_seed(app, seeded):
    assert app.test_cli_runner().invoke(args=["seed-accounts"]).exit_code == 0
    with app.app_context():
        users = connection().execute("SELECT * FROM users").fetchall()
        assert len(users) == 3
        for user in users:
            assert user["password_hash"].startswith("scrypt:")
            assert check_password_hash(user["password_hash"], seeded[1][user["email"].split("@")[0]])
        assert connection().execute("SELECT count(*) FROM orders").fetchone()[0] == 2
        assert connection().execute("SELECT count(*) FROM order_items").fetchone()[0] == 2
        with pytest.raises(sqlite3.IntegrityError):
            connection().execute("UPDATE orders SET owner_id=-1")


@pytest.mark.parametrize("email", ["avery@example.test", "unknown@example.test"])
def test_failed_login(app, email):
    client = app.test_client()
    token = csrf(client.get("/login"))
    response = client.post("/login", data={"email": email, "password": "incorrect", "csrf": token})
    assert response.status_code == 401 and b"Invalid email or password" in response.data
    assert client.get("/profile").status_code == 401


@pytest.mark.parametrize(("method", "url"), [
    ("get", "/profile"), ("post", "/profile"), ("get", "/orders"), ("get", "/orders/1"),
    ("get", "/admin/orders"), ("get", "/admin/orders/1/history"), ("post", "/admin/orders/1/ship"), ("post", "/logout"),
])
def test_logged_out_access(app, method, url):
    assert getattr(app.test_client(), method)(url).status_code == 401
    if url.endswith("/ship"):
        with app.app_context():
            assert connection().execute("SELECT status FROM orders WHERE id=1").fetchone()[0] == "processing"
            assert connection().execute("SELECT count(*) FROM order_transition_events").fetchone()[0] == 0


def test_invalid_cookie_public_and_private_access(app):
    client = app.test_client()
    client.set_cookie(COOKIE, "unrecognized-session")

    catalog = client.get("/", query_string={"q": "Pocket Ruler"})
    assert catalog.status_code == 200
    assert b">Pocket Ruler</a>" in catalog.data
    assert client.get("/profile").status_code == 401


@pytest.mark.parametrize(("name", "own", "other", "total"), [
    ("avery", 1, 2, "€17.00"), ("morgan", 2, 1, "€24.00"),
])
def test_customer_boundary(app, seeded, name, own, other, total):
    client, token = sign_in(app, name, seeded)
    listing = client.get("/orders", query_string={"owner_id": other}).data
    assert f"VC-100{own}".encode() in listing and f"VC-100{other}".encode() not in listing
    assert total in client.get(f"/orders/{own}").get_data(as_text=True)
    denied = client.get(f"/orders/{other}")
    absent = client.get("/orders/999")
    assert denied.status_code == absent.status_code == 404 and denied.data == absent.data
    assert client.get("/admin/orders").status_code == 403
    assert client.get(f"/admin/orders/{own}/history").status_code == 403
    assert client.post(f"/admin/orders/{own}/ship", data={"csrf": token, "role": "admin"}).status_code == 403
    response = client.post("/profile", data={"csrf": token, "display_name": "A & B",
                                             "user_id": other, "role": "admin", "email": "x@example.test"})
    assert response.status_code == 303
    assert b"A &amp; B" in client.get("/profile").data
    with app.app_context():
        rows = connection().execute("SELECT * FROM users ORDER BY id").fetchall()
        assert rows[own-1]["email"] == f"{name}@example.test" and rows[own-1]["role"] == "customer"
        assert rows[other-1]["display_name"] != "A & B"
        assert connection().execute("SELECT count(*) FROM order_transition_events").fetchone()[0] == 0
        assert connection().execute("SELECT status FROM orders WHERE id=?", (own,)).fetchone()[0] == "processing"


def test_admin_scope_and_transition(app, seeded):
    admin, token = sign_in(app, "ops", seeded)
    customer, _ = sign_in(app, "avery", seeded)
    queue = admin.get("/admin/orders")
    assert queue.status_code == 200 and all(ref in queue.data for ref in (b"VC-1001", b"VC-1002"))
    assert admin.get("/orders/1").status_code == admin.get("/orders").status_code == 403
    assert admin.post("/admin/orders/1/ship", data={"csrf": token, "owner_id": 2,
                      "status": "cancelled", "reference": "Changed", "unit_cents": 1}).status_code == 303
    detail = customer.get("/orders/1").get_data(as_text=True)
    assert all(value in detail for value in ("shipped", "VC-1001", "€17.00"))
    assert admin.post("/admin/orders/1/ship", data={"csrf": token}).status_code == 409
    assert admin.post("/admin/orders/999/ship", data={"csrf": token}).status_code == 404
    with app.app_context():
        assert [tuple(row) for row in connection().execute(
            "SELECT order_id, event_type FROM order_transition_events"
        )] == [(1, "shipment")]


@pytest.mark.parametrize("foreign", [False, True])
def test_csrf_for_all_writes(app, seeded, foreign):
    client = app.test_client()
    client.get("/login")
    data = {"csrf": csrf(app.test_client().get("/login"))} if foreign else {}
    assert client.post("/login", data={**data, "email": "ops@example.test", "password": seeded[1]["ops"]}).status_code == 400
    assert client.get("/profile").status_code == 401
    admin, _ = sign_in(app, "ops", seeded)
    for url in ("/profile", "/admin/orders/1/ship", "/logout"):
        assert admin.post(url, data={**data, "display_name": "Changed"}).status_code == 400
    assert b"Operations" in admin.get("/profile").data
    with app.app_context():
        assert connection().execute("SELECT status FROM orders WHERE id=1").fetchone()[0] == "processing"
        assert connection().execute("SELECT count(*) FROM order_transition_events").fetchone()[0] == 0


def test_session_rotation_and_revocation(app, seeded):
    client = app.test_client()
    prelogin = client.get("/login")
    initial = client.get_cookie(COOKIE).value
    assert "HttpOnly" in prelogin.headers["Set-Cookie"] and "SameSite=Strict" in prelogin.headers["Set-Cookie"]
    assert client.post("/login", data={"csrf": csrf(prelogin), "email": "avery@example.test",
                                       "password": seeded[1]["avery"]}).status_code == 303
    current = client.get_cookie(COOKIE).value
    assert current != initial
    replay = app.test_client()
    replay.set_cookie(COOKIE, initial)
    assert replay.get("/profile").status_code == 401
    profile = client.get("/profile")
    assert profile.cache_control.no_store
    assert client.post("/logout", data={"csrf": csrf(profile)}).status_code == 303
    replay.set_cookie(COOKIE, current)
    assert replay.get("/profile").status_code == 401
    assert replay.post("/profile", data={"csrf": csrf(profile), "display_name": "Changed"}).status_code == 401
    assert client.get_cookie(COOKIE) is None
    assert csrf(client.get("/login")) != csrf(profile)
    with app.app_context():
        assert connection().execute("SELECT display_name FROM users WHERE id=1").fetchone()[0] == "Avery"


@pytest.mark.parametrize("field", ["last_seen", "expires"])
def test_expiration(app, seeded, field):
    client, old_csrf = sign_in(app, "avery", seeded)
    token = client.get_cookie(COOKIE).value
    with app.app_context(), connection() as db:
        assert db.execute("SELECT token_hash FROM sessions").fetchone()[0] == hashlib.sha256(token.encode()).hexdigest()
        sql = {"last_seen": "UPDATE sessions SET last_seen=0", "expires": "UPDATE sessions SET expires=0"}
        db.execute(sql[field])
    assert client.get("/orders").status_code == 401
    assert client.post("/profile", data={"csrf": old_csrf, "display_name": "Changed"}).status_code == 401
    fresh = csrf(client.get("/login"))
    assert fresh != old_csrf
    credentials = {"email": "avery@example.test", "password": seeded[1]["avery"]}
    assert client.post("/login", data={**credentials, "csrf": old_csrf}).status_code == 400
    assert client.post("/login", data={**credentials, "csrf": fresh}).status_code == 303
    assert b"Avery" in client.get("/profile").data


def test_https_cookie_configuration(app):
    app.config["SESSION_COOKIE_SECURE"] = True
    response = app.test_client().get("/login", base_url="https://localhost")
    assert "Secure;" in response.headers["Set-Cookie"]


def test_live_role_demotion(app, seeded):
    admin, token = sign_in(app, "ops", seeded)
    assert admin.get("/admin/orders").status_code == 200
    with app.app_context(), connection() as db:
        db.execute("UPDATE users SET role='customer' WHERE email='ops@example.test'")
    assert admin.get("/profile").status_code == 200
    assert admin.get("/admin/orders").status_code == 403
    assert admin.post("/admin/orders/1/ship", data={"csrf": token}).status_code == 403
    assert admin.get("/admin/orders/1/history").status_code == 403
    orders = admin.get("/orders")
    assert orders.status_code == 200 and b"No orders yet" in orders.data
    with app.app_context():
        assert connection().execute("SELECT status FROM orders WHERE id=1").fetchone()[0] == "processing"


def test_unsupported_order_identifiers(app, seeded):
    customer, _ = sign_in(app, "avery", seeded)
    admin, token = sign_in(app, "ops", seeded)
    for value in ("abc", "-1", "1.5", "0", str(2**63), "9" * 4500):
        assert customer.get(f"/orders/{value}").status_code == 404
        assert admin.get(f"/admin/orders/{value}/history").status_code == 404
        assert admin.post(f"/admin/orders/{value}/ship", data={"csrf": token}).status_code == 404
    with app.app_context():
        assert connection().execute("SELECT count(*) FROM orders WHERE status='shipped'").fetchone()[0] == 0


def test_two_concurrent_ship_requests(app, seeded):
    sessions = [sign_in(app, "ops", seeded) for _ in range(2)]
    ready = Barrier(2, timeout=5)

    def ship(session):
        client, token = session
        ready.wait()
        return client.post("/admin/orders/1/ship", data={"csrf": token}).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(ship, sessions)) == [303, 409]
    with app.app_context():
        assert connection().execute("SELECT status FROM orders WHERE id=1").fetchone()[0] == "shipped"
        assert [row["order_id"] for row in connection().execute(
            "SELECT order_id FROM order_transition_events"
        )] == [1]


def test_anonymous_allocation_budget(app, monkeypatch):
    monkeypatch.setattr("velora.throttle.monotonic", lambda: 100)
    first = app.test_client()
    token = csrf(first.get("/login"))
    for _ in range(19):
        assert app.test_client().get("/login").status_code == 200
    denied = app.test_client().get("/login")
    assert denied.status_code == 429 and denied.headers["Retry-After"] == "60"
    assert "Set-Cookie" not in denied.headers
    assert csrf(first.get("/login")) == token
    assert app.test_client().head("/login").status_code == 200
    with app.app_context():
        assert connection().execute("SELECT count(*) FROM sessions").fetchone()[0] == 20
    monkeypatch.setattr("velora.throttle.monotonic", lambda: 160)
    assert app.test_client().get("/login").status_code == 200


def test_login_attempt_budget(app, seeded, monkeypatch):
    monkeypatch.setattr("velora.throttle.monotonic", lambda: 100)
    client = app.test_client()
    form = {"csrf": csrf(client.get("/login")), "email": "avery@example.test", "password": "incorrect"}
    for _ in range(10):
        assert client.post("/login", data=form).status_code == 401
    other = app.test_client()
    valid = {"email": "morgan@example.test", "password": seeded[1]["morgan"], "csrf": csrf(other.get("/login"))}
    with monkeypatch.context() as patch:
        def unexpected_hash(*args):
            pytest.fail("Throttled request reached password verification")
        patch.setattr("velora.access.check_password_hash", unexpected_hash)
        denied = other.post("/login", data=valid)
    assert denied.status_code == 429 and denied.headers["Retry-After"] == "60"
    monkeypatch.setattr("velora.throttle.monotonic", lambda: 160)
    assert other.post("/login", data=valid).status_code == 303


@pytest.mark.parametrize(("idle_seconds", "expected_status"), [(899, 200), (900, 401)])
def test_idle_timeout_boundary(app, seeded, monkeypatch, idle_seconds, expected_status):
    from types import SimpleNamespace

    now = 1_800_000_000
    monkeypatch.setattr("velora.access.time", SimpleNamespace(time=lambda: now))
    client, _ = sign_in(app, "morgan", seeded)
    now += idle_seconds
    assert client.get("/profile").status_code == expected_status


def test_stored_profile_attribute_encoding(app, seeded):
    client, token = sign_in(app, "morgan", seeded)
    marker = '<em>Velora</em> & "Ink"'
    saved = client.post("/profile", data={"csrf": token, "display_name": marker})
    assert saved.status_code == 303
    with app.app_context():
        row = connection().execute("SELECT display_name FROM users WHERE email=?", ("morgan@example.test",)).fetchone()
        assert row["display_name"] == marker
    page = client.get("/profile")
    assert page.status_code == 200
    assert b'name="display_name" value="&lt;em&gt;Velora&lt;/em&gt; &amp; &#34;Ink&#34;"' in page.data
    assert marker.encode() not in page.data


def assert_browser_headers(response, status, mimetype="text/html"):
    assert response.status_code == status
    assert response.mimetype == mimetype
    # Inspect the wire values independently of the application's policy definition.
    assert response.headers.getlist("Content-Security-Policy") == [
        "default-src 'none'; style-src 'self'; base-uri 'none'; "
        "form-action 'self'; frame-ancestors 'none'"
    ]
    assert response.headers.getlist("X-Frame-Options") == ["DENY"]
    assert response.headers.getlist("X-Content-Type-Options") == ["nosniff"]


@pytest.mark.parametrize(("path", "status"), [
    ("/", 200), ("/?q=notebook", 200), ("/products/1", 200),
    ("/login", 200), ("/profile", 401), ("/missing-page", 404),
])
def test_browser_headers_on_guest_responses(app, path, status):
    assert_browser_headers(app.test_client().get(path), status)


def test_browser_headers_on_stylesheet(app):
    response = app.test_client().get("/static/catalog.css")
    assert_browser_headers(response, 200, "text/css")
    assert not response.cache_control.no_store


def test_browser_headers_on_customer_responses(app, seeded):
    customer, token = sign_in(app, "avery", seeded)
    profile = customer.get("/profile")
    assert_browser_headers(profile, 200)
    assert profile.cache_control.no_store
    assert_browser_headers(customer.get("/admin/orders"), 403)
    assert_browser_headers(customer.post("/profile"), 400)
    saved = customer.post("/profile", data={"display_name": "Avery", "csrf": token})
    assert_browser_headers(saved, 303)
    assert saved.location == "/profile"


def test_browser_headers_on_fulfillment(app, seeded):
    admin, token = sign_in(app, "ops", seeded)
    assert_browser_headers(admin.get("/admin/orders"), 200)
    url = "/admin/orders/1/ship"
    assert_browser_headers(admin.post(url, data={"csrf": token}), 303)
    assert_browser_headers(admin.post(url, data={"csrf": token}), 409)


def test_shipment_attribution_and_private_history(app, seeded):
    # Use a second administrator so a fixed Operations ID cannot pass the test.
    with app.app_context(), connection() as db:
        db.execute("UPDATE users SET role='admin' WHERE email='morgan@example.test'")
        actor_id = db.execute("SELECT id FROM users WHERE email='morgan@example.test'").fetchone()[0]
    admin, token = sign_in(app, "morgan", seeded)
    history_url = "/admin/orders/1/history"
    assert history_url.encode() in admin.get("/admin/orders").data
    assert b"No recorded fulfillment events" in admin.get(history_url).data
    assert admin.get("/admin/orders/999/history").status_code == 404
    claims = {"actor_id": "999", "role": "customer", "occurred_at": "1970-01-01T00:00:00Z",
              "previous_status": "shipped", "new_status": "processing", "event_type": "cancel"}
    # Use the same database clock and precision on both sides of the HTTP request.
    clock_sql = "SELECT strftime('%Y-%m-%dT%H:%M:%fZ', 'now')"
    with app.app_context():
        start = connection().execute(clock_sql).fetchone()[0]
    result = admin.post("/admin/orders/1/ship", data={"csrf": token, **claims})
    assert result.status_code == 303 and result.location == "/admin/orders"
    with app.app_context(), connection() as db:
        event, = db.execute("SELECT * FROM order_transition_events").fetchall()
        assert event["order_id"] == 1 and event["actor_id"] == actor_id
        assert (event["event_type"], event["previous_status"], event["new_status"]) == (
            "shipment", "processing", "shipped"
        )
        assert event["occurred_at"].endswith("Z")
        occurred = datetime.fromisoformat(event["occurred_at"])
        assert occurred.tzinfo == UTC
        assert start <= event["occurred_at"] <= db.execute(clock_sql).fetchone()[0]
        assert db.execute("SELECT status FROM orders WHERE id=1").fetchone()[0] == "shipped"
        password_hash = db.execute("SELECT password_hash FROM users WHERE id=?", (actor_id,)).fetchone()[0]
    response = admin.get(history_url)
    assert_browser_headers(response, 200)
    assert response.cache_control.no_store
    page = response.get_data(as_text=True)
    for value in ("VC-1001", f"Event {event['id']}", "shipment", "processing → shipped",
                  f"Administrator #{actor_id}", event["occurred_at"]):
        assert value in page
    for private in (token, admin.get_cookie(COOKIE).value, password_hash, "@example.test"):
        assert private not in page
    assert b"No recorded fulfillment events" in admin.get("/admin/orders/2/history").data
    customer, _ = sign_in(app, "avery", seeded)
    assert customer.get(history_url).status_code == 403
    assert app.test_client().get(history_url).status_code == 401
    for method in (admin.post, admin.patch, admin.delete):
        assert method(history_url).status_code == 405


def test_audit_insert_failure_rolls_back_shipment(app, seeded):
    admin, token = sign_in(app, "ops", seeded)
    with app.app_context(), connection() as db:
        db.execute("CREATE TRIGGER reject_test_event BEFORE INSERT ON order_transition_events "
                   "BEGIN SELECT RAISE(ABORT, 'fixture insert failure'); END")
    app.config["PROPAGATE_EXCEPTIONS"] = False
    response = admin.post("/admin/orders/1/ship", data={"csrf": token})
    assert response.status_code == 500
    assert b"fixture insert failure" not in response.data
    with app.app_context(), connection() as db:
        assert db.execute("SELECT status FROM orders WHERE id=1").fetchone()[0] == "processing"
        assert db.execute("SELECT count(*) FROM order_transition_events").fetchone()[0] == 0
        db.execute("DROP TRIGGER reject_test_event")
    assert admin.post("/admin/orders/1/ship", data={"csrf": token}).status_code == 303
    with app.app_context():
        assert connection().execute("SELECT count(*) FROM order_transition_events").fetchone()[0] == 1
