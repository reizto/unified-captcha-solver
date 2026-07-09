# Unified CAPTCHA Solver

Unified local CAPTCHA/Cloudflare helper service merged and cleaned from three public repos.

> Default target: private VPS/local use. The API binds to `127.0.0.1` by default and should not be exposed publicly without auth and network controls.

## Sources

- https://github.com/najibyahya/Boterdrop-Solver
- https://github.com/Wawanahayy/captcha-skill
- https://github.com/BotsForge/CloudFlare

See [`ATTRIBUTION.md`](ATTRIBUTION.md) for source/license notes and [`COMPARISON.md`](COMPARISON.md) for the repo-by-repo verdict.

## What this repo keeps

- Camoufox browser pool solver from the Boterdrop/captcha-skill family.
- Turnstile, Cloudflare clearance, AWS WAF, and reCAPTCHA v3 endpoint style.
- OCR/LLM fallback `/solve` endpoint from captcha-skill.
- BotsForge ideas documented as reference for future CapSolver-compatible endpoints, but not used as the default runtime because it requires heavier GUI/Patchright/pyautogui flow.

## Improvements over upstreams

- Safer localhost bind: `127.0.0.1:8003`.
- A1/ARM-friendly default pool: `workers=1`, `pages_per_worker=1`.
- Optional API key auth.
- SSRF guard for URL-fetching endpoints.
- `/health` and `/stats` endpoints.
- Single project config file: `config.example.yaml`.
- **3-tier Turnstile fallback chain**: browser (Camoufox) → 2captcha → YesCaptcha (multi-key), so a failed local solve auto-hands off to paid solvers instead of erroring.
- Docker Compose example.
- systemd service template.
- Smoke test script.
- Full attribution docs.

## Quick start

```bash
git clone https://github.com/reizto/unified-captcha-solver.git
cd unified-captcha-solver
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Open docs:

```text
http://127.0.0.1:8003/docs
```

Run smoke test:

```bash
python scripts/smoke_test.py http://127.0.0.1:8003
```

## Docker

```bash
cp .env.example .env
docker compose up -d --build
curl http://127.0.0.1:8003/health
```

## systemd

From a checked-out repo on the server:

```bash
chmod +x scripts/install_systemd.sh
./scripts/install_systemd.sh
```

Default install path: `/opt/unified-captcha-solver`.

## API

See [`docs/API.md`](docs/API.md).

Benchmarks: [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md).

Core endpoints:

- `GET /health`
- `GET /stats`
- `GET /turnstile?url=...&sitekey=...`
- `GET /clearance?url=...&timeout=60`
- `GET /aws-token?url=...`
- `GET|POST /recaptchaV3`
- `POST /solve`
- `GET /result?id=<task_id>`

## Turnstile fallback chain

`/turnstile` solves in three tiers. If a tier fails, the next one is tried automatically before the request errors:

1. **Browser (Camoufox)** — local headless solve, `MAX_ROUNDS` retries. Free, no external cost.
2. **2captcha** — modern JSON API v2 (`createTask` / `getTaskResult`). The legacy `in.php` GET API is deprecated for Turnstile and returns `ERROR_BAD_PARAMETERS`.
3. **YesCaptcha** — CapSolver-compatible `createTask` API, supports multiple client keys tried in order so an exhausted/blocked key does not kill the fallback.

Enable/configure in `config.yaml` (`twocaptcha:` / `yescaptcha:` sections). Keys are best supplied via environment variables so they never land in the repo:

```bash
export TWOCAPTCHA_API_KEY="your_2captcha_key"
export YESCAPTCHA_API_KEY="key1,key2"   # comma-separated for multiple keys
```

Cloudflare Challenge-page params (`action`, `data`, `pagedata`) are forwarded to both services when provided; standalone widgets need only `sitekey` + `url`. The successful solver is reported in the result JSON as `"solver": "2captcha" | "yescaptcha"`.

## Test status from initial A1 run

Passed:

- `/health`
- dummy Turnstile: returned `XXXX.DUMMY.TOKEN.XXXX`
- OCR `/solve`: generated image `AB12` read as `AB12`

Environment-sensitive:

- `/clearance` worked in earlier direct upstream tests, but a later unified run on the same Oracle IP timed out on Cloudflare `Just a moment...`. Treat clearance as IP/browser/Cloudflare-state sensitive, not guaranteed.

## Security note

This project automates browser interactions and CAPTCHA-related flows. Use only where you have permission and keep the service private. Do not expose it directly on the public internet.
