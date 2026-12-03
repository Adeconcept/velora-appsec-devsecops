"""Check the inventory against Velora's fully pinned Python 3.12 manifest."""
import json
import sys
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


def pins(path):
    expected = {}
    for line in path.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        requirement = Requirement(line)
        specs = list(requirement.specifier)
        if (len(specs) != 1 or specs[0].operator != "==" or "*" in specs[0].version
                or requirement.marker or requirement.url or requirement.extras):
            raise ValueError(f"Expected one unconditional exact pin for {requirement.name}")
        name = canonicalize_name(requirement.name)
        if name in expected:
            raise ValueError(f"Duplicate pin for {name}")
        expected[name] = specs[0].version
    if not expected:
        raise ValueError("Empty project manifest")
    return expected


if __name__ == "__main__":
    expected = pins(Path(sys.argv[1]))
    report = json.loads(Path(sys.argv[2]).read_text())
    observed = {canonicalize_name(row["name"]): row["version"] for row in report["dependencies"]}
    if expected != observed:
        raise SystemExit(f"Audit inventory mismatch: expected {expected}, observed {observed}")
    print(f"Verified {len(expected)} exact package pins against the audit report.")
