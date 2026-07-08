# Unified CAPTCHA Solver

Merged/improved from:
- `najibyahya/Boterdrop-Solver` — stable Camoufox `/turnstile`, `/clearance`, AWS WAF, reCAPTCHA v3 base.
- `Wawanahayy/captcha-skill` — browser solver plus `/solve` OCR/LLM image CAPTCHA endpoint.
- `BotsForge/CloudFlare` — CapSolver-compatible API idea + interactive Patchright lessons; not imported as runtime default because it needs GUI/Chrome/pyautogui and is less VPS-friendly.

## Verdict

`captcha-skill` is the best base. Boterdrop is simpler but mostly duplicated. BotsForge is useful as a compatibility/reference layer, but not the default runtime on ARM VPS.

## Improvements

- Localhost bind by default (`127.0.0.1:8003`).
- Optional API key auth (`x-api-key` or `Authorization: Bearer`).
- SSRF guard for target URL endpoints (blocks private/loopback targets by default).
- A1/ARM-friendly defaults: 1 worker, 1 page, Playwright 1.49.1.
- `/health` and `/stats` endpoints.
- Single YAML config.
- Smoke test script.

## Run

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python run.py
```

## Smoke test

```bash
python scripts/smoke_test.py http://127.0.0.1:8003
```
