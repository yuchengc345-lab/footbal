# World Cup Match Analysis Agent

Local API and Web UI for single-match football total-goals analysis.

## What It Does

- Accepts two teams, match date, competition, and optional manual notes.
- Produces total-goals probabilities for `0`, `1`, `2`, `3`, `4`, and `5+`.
- Shows summary, confidence, key factors, risks, data gaps, and sources.
- Uses a modular backend pipeline designed for public-source extraction and future search integration.

## Backend

Install dependencies:

```bash
python3 -m pip install -e ".[dev]"
```

Run tests:

```bash
pytest tests -v
```

Start the API:

```bash
./start-api-local.sh
```

Check API health:

```bash
curl -sS http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## Frontend

Install dependencies:

```bash
cd web
npm install
```

This project pins Rollup to `@rollup/wasm-node` in `web/package.json` so installs can avoid native Rollup optional dependency issues in restricted environments.

Run tests:

```bash
cd web
npm test
```

Build the Web UI:

```bash
cd web
npm run build
```

Start the Web UI:

```bash
./start-webui-local.sh
```

Open:

```text
http://127.0.0.1:5173
```

If port `5173` is already in use, Vite will print the actual local URL, such as `http://localhost:5174/`.

### Codex NPM Caveat

Plain `npm` may be unavailable in this Codex environment. When needed, run frontend commands with the bundled Node runtime and npm CLI:

```bash
cd web
/Users/woshiyiduoyun/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node /private/tmp/npm-package/bin/npm-cli.js test
/Users/woshiyiduoyun/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node /private/tmp/npm-package/bin/npm-cli.js run build
```
