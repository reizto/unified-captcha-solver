# Attribution and third-party sources

This repository is a cleaned-up unified solver built from three public repositories plus local integration changes.

## Source repositories

| Source | Upstream URL | License status observed | What was used |
|---|---|---|---|
| Boterdrop-Solver | https://github.com/najibyahya/Boterdrop-Solver | MIT License, copyright 2025 Lu明非会长 | Browser-based Turnstile/clearance/API behavior was used as reference. |
| captcha-skill | https://github.com/Wawanahayy/captcha-skill | MIT License, copyright 2026 Timplexz | Main runtime base: Camoufox FastAPI solver and OCR/LLM image CAPTCHA solver. |
| BotsForge CloudFlare | https://github.com/BotsForge/CloudFlare | No LICENSE file observed in the cloned repo at cleanup time | Used as reference only for CapSolver-style task API and non-headless/interactive strategy notes. Runtime code was not imported as the default solver. |

## Local changes added in this repo

- Safer default bind: `127.0.0.1`.
- A1/ARM-friendly browser pool defaults: one worker and one page.
- Single YAML-facing project config.
- Optional API key auth.
- URL validation/SSRF guard for browser-fetching endpoints.
- `/health` and `/stats` endpoints.
- Smoke test script.
- Documentation/runbook/systemd/Docker assets.

## License note

The main imported runtime is MIT-licensed upstream. MIT notices from imported MIT projects are preserved below.

### Boterdrop-Solver MIT notice

```text
MIT License
Copyright (c) 2025 Lu明非会长
```

### captcha-skill MIT notice

```text
MIT License
Copyright (c) 2026 Timplexz
```

BotsForge/CloudFlare is documented as a reference source only because no explicit license file was present in the checked clone.
