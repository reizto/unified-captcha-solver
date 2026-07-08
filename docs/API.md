# API reference

Base URL: `http://127.0.0.1:8003`

If `CAPTCHA_API_KEY` / `server.api_key` is set, send either:

```http
x-api-key: <key>
```

or:

```http
Authorization: Bearer <key>
```

## Health

```bash
curl http://127.0.0.1:8003/health
```

## Stats

```bash
curl http://127.0.0.1:8003/stats
```

## Turnstile token

```bash
curl 'http://127.0.0.1:8003/turnstile?url=https://example.com&sitekey=1x00000000000000000000AA'
curl 'http://127.0.0.1:8003/result?id=<task_id>'
```

## Cloudflare clearance cookie

```bash
curl 'http://127.0.0.1:8003/clearance?url=https://dash.cloudflare.com/sign-up&timeout=60'
curl 'http://127.0.0.1:8003/result?id=<task_id>'
```

Expected success fields include `cf_clearance`, cookies, and browser user-agent depending on upstream runtime behavior.

## Image/text CAPTCHA solve

```bash
curl -X POST http://127.0.0.1:8003/solve \
  -H 'content-type: application/json' \
  -d '{"image":"<base64-png>","type":"image_text","use_hermes_cli":false}'
```

Supported `type` values come from the upstream image solver and include text/math/grid-style prompts.

## Security defaults

- Server binds to localhost by default.
- Browser-fetching endpoints validate target URLs and block private/loopback IPs by default.
- Do not expose this service directly to the internet. Put it behind SSH/Tailscale/reverse proxy auth if needed.
