# Runbook

## Local install

```bash
git clone https://github.com/reizto/unified-captcha-solver.git
cd unified-captcha-solver
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python run.py
```

## Smoke test

In another shell:

```bash
. .venv/bin/activate
python scripts/smoke_test.py http://127.0.0.1:8003
```

Expected minimum pass:

- `/health` returns `ok: true`
- dummy Turnstile returns `XXXX.DUMMY.TOKEN.XXXX`
- OCR reads generated `AB12` image

`/clearance` can be environment/IP sensitive; Cloudflare may fail it on datacenter IPs or after repeated tests.

## A1/low-RAM recommended config

```yaml
browser:
  headless: true
  workers: 1
  pages_per_worker: 1
```

## Tailscale/residential tests

If testing sensitive Cloudflare flows, try routing through the residential exit node first, then restore normal routing after the test.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Camoufox launch error | Playwright version mismatch | keep `playwright==1.49.1` |
| `/clearance` stuck on `Just a moment...` | Cloudflare does not auto-pass current IP/browser | try non-headless/residential exit or longer timeout |
| OCR bad output | noisy image | use LLM fallback/vision model or adjust OCR preprocessing |
| high RAM | too many workers/pages | set workers=1/pages=1 |
