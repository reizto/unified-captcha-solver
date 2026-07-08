# Repo comparison

| Repo | Keep | Drop / concern | Verdict |
|---|---|---|---|
| Boterdrop-Solver | Simple Camoufox FastAPI browser token/cookie solver; tested on A1 ARM; `/clearance` works vs CF signup outer challenge | Duplicates captcha-skill; no image OCR/LLM; default config too aggressive/public bind | Good reference, not final base |
| Wawanahayy/captcha-skill | Superset: Turnstile, cf_clearance, AWS WAF, recaptchaV3, plus `/solve` OCR+LLM; tested on A1 ARM; best feature set | Mixed JSON/YAML config; default workers too high; no auth/SSRF guard | Best base |
| BotsForge/CloudFlare | CapSolver-like `/createTask` + `/getTaskResult`; interactive browser click strategy may help non-headless Turnstile | Patchright+Chrome+pyautogui+Xvfb; heavier, less ARM/VPS-friendly; only Turnstile; more moving parts | Keep as optional future compatibility layer, not default runtime |

## Real tests performed

- Boterdrop: dummy Turnstile returned `XXXX.DUMMY.TOKEN.XXXX`; CF dashboard signup `/clearance` returned `cf_clearance` in ~3s.
- captcha-skill: `/docs` 200; dummy Turnstile returned `XXXX.DUMMY.TOKEN.XXXX`; CF dashboard signup `/clearance` returned `cf_clearance` in ~3s; OCR `/solve` read generated `AB12` image correctly.
- BotsForge: inspected for merge decision; not selected as default due GUI/Chrome/pyautogui requirements.
