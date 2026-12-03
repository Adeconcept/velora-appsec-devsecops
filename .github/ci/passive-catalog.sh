#!/usr/bin/env bash
# Run on a disposable Linux Docker host.
set -euo pipefail

app="velora-catalog-${GITHUB_RUN_ID:-local}"
work=$(mktemp -d)
trap 'docker rm -f "$app" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT
mkdir "$work/build"
install -d -m 1777 "$work/report"
cp -R velora requirements-dev.txt "$work/build/"
cp .github/ci/catalog.Dockerfile "$work/build/Dockerfile"
docker build --quiet -t "$app" "$work/build"
docker run -d --name "$app" --network none --cap-drop ALL --security-opt no-new-privileges "$app"

# Wait for the seeded catalog, not just an open socket.
docker exec -i "$app" python - <<'PY'
from time import monotonic, sleep
from urllib.error import URLError
from urllib.request import urlopen

deadline = monotonic() + 30
while True:
    try:
        with urlopen("http://127.0.0.1:5050/", timeout=2) as page:
            if b"Field Notebook" not in page.read():
                raise RuntimeError("Seeded catalog missing")
        break
    except URLError:
        if monotonic() >= deadline:
            raise
        sleep(0.5)
PY

# Only the two containers share this loopback. No published port or outbound route.
docker run --rm --network "container:$app" --cap-drop ALL --security-opt no-new-privileges \
  -v "$PWD/.github/ci/catalog-plan.yaml:/plan.yaml:ro" -v "$work/report:/zap/wrk" \
  ghcr.io/zaproxy/zaproxy@sha256:d0fa70b1d435b883ed66ab97f8b50a5406dc75e9fbaeef80a8884293c8f9437c \
  zap.sh -cmd -silent -autorun /plan.yaml

# Keep rule metadata. Raw HTTP evidence and request or response values stay private.
jq -e 'if ([.site[]."@name"] == ["http://127.0.0.1:5050"])
       then {version:.["@version"], alerts:[.site[].alerts[] |
             {rule:.pluginid, name:.name, risk:.riskdesc, count:.count}]}
       else error("Expected the loopback catalog in the ZAP report") end' \
   "$work/report/catalog.json" | tee "${RUNNER_TEMP:-/tmp}/zap-summary.json"
