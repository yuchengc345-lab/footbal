#!/usr/bin/env bash
set -euo pipefail

python3 -m uvicorn worldcup_agent.api:app --app-dir src --host 127.0.0.1 --port 8000
