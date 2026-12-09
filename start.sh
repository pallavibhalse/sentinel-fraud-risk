#!/usr/bin/env bash
set -euo pipefail

uvicorn fraud_risk.api:app --host 127.0.0.1 --port 8000 &
api_pid=$!
streamlit_pid=""
trap 'kill "$api_pid" 2>/dev/null || true; if [[ -n "$streamlit_pid" ]]; then kill "$streamlit_pid" 2>/dev/null || true; fi' EXIT

python - <<'PY'
import time
import urllib.error
import urllib.request

for _ in range(90):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=2) as response:
            if response.status == 200:
                break
    except (urllib.error.URLError, TimeoutError):
        time.sleep(2)
else:
    raise SystemExit("Scoring API did not become healthy within 180 seconds")
PY

streamlit run dashboard/app.py \
  --server.address=127.0.0.1 \
  --server.port=8501 \
  --server.headless=true \
  --server.enableCORS=false &
streamlit_pid=$!

export PORT="${PORT:-8501}"
envsubst '${PORT}' < nginx.conf.template > /tmp/nginx.conf
nginx -g 'daemon off;' -c /tmp/nginx.conf
