# Benchmarks

Environment: Oracle A1 ARM VPS, unified solver localhost, `workers=1`, `pages_per_worker=1`, Camoufox headless.

Run date: 2026-07-08 WIB.

| Test | Target | Result | Wall time | Solver-reported time |
|---|---|---:|---:|---:|
| Health | `/health` | pass | 6.041s | n/a |
| Turnstile dummy #1 | `example.com` + CF dummy sitekey | pass | 2.220s | 1.899s |
| Turnstile dummy #2 | `example.com` + CF dummy sitekey | pass | 2.228s | 2.099s |
| Turnstile dummy #3 | `example.com` + CF dummy sitekey | pass | 2.224s | 2.088s |
| OCR generated `AB12` | local generated PNG | pass | 0.259s | <0.001s |
| OCR generated `7GHT` | local generated PNG | pass | 0.175s | <0.001s |
| OCR generated `K9P2` | local generated PNG | pass | 0.174s | <0.001s |
| OCR BotDetect sample 1 | repo sample jpg | fail / LLM fallback not configured | 0.173s | n/a |
| OCR BotDetect sample 2 | repo sample jpg | fail / LLM fallback not configured | 0.260s | n/a |
| OCR BotDetect sample 3 | repo sample jpg | fail / LLM fallback not configured | 0.259s | n/a |
| Cloudflare clearance | `dash.cloudflare.com/sign-up` | pass, `cf_clearance` returned | 3.248s | 2.207s |

## Notes

- Dummy Turnstile returns Cloudflare's expected test token: `XXXX.DUMMY.TOKEN.XXXX`.
- Clean/generated image text CAPTCHAs are solved by Tesseract OCR in ~0.17-0.26s wall time.
- Noisy BotDetect samples need a configured vision/LLM fallback; OCR-only did not pass those samples.
- Cloudflare clearance is IP/browser-state sensitive. This run passed and returned `cf_clearance` plus user-agent/cookies, but previous repeated tests on the same datacenter IP sometimes timed out on `Just a moment...`.
