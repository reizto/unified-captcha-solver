from __future__ import annotations
import time
from pathlib import Path
from fastapi import FastAPI, Request
from .config import load_config
from .security import verify_api_key, validate_target_url
from .captcha_solver import ClearanceAPIServer

START = time.time()
CFG = load_config()

_alias = Path(__file__).with_name("solver.py")
_src = Path(__file__).with_name("image_solver.py")
if not _alias.exists() and _src.exists():
    try:
        _alias.symlink_to(_src.name)
    except Exception:
        _alias.write_text(_src.read_text())

browser_cfg = CFG.get("browser", {})
server_cfg = CFG.get("server", {})
sec_cfg = CFG.get("security", {})

inner = ClearanceAPIServer(
    headless=browser_cfg.get("headless", True),
    thread=browser_cfg.get("workers", 1),
    page_count=browser_cfg.get("pages_per_worker", 1),
    proxy_support=browser_cfg.get("proxy_support", False),
    proxy_file=browser_cfg.get("proxy_file", "proxies.txt"),
    cleanup_interval_minutes=browser_cfg.get("cleanup_interval_minutes", 30),
)
app: FastAPI = inner.app
app.title = "Unified CAPTCHA Solver"
app.version = "0.1.0"

@app.middleware("http")
async def auth_and_ssrf_guard(request: Request, call_next):
    if request.url.path not in ("/health", "/docs", "/openapi.json"):
        verify_api_key(request, server_cfg.get("api_key", ""))
    if request.url.path in ("/turnstile", "/clearance", "/inspect", "/aws-token", "/recaptchaV3"):
        url = request.query_params.get("url") or request.query_params.get("domain")
        if url:
            validate_target_url(url, allow_private=sec_cfg.get("allow_private_targets", False), schemes=tuple(sec_cfg.get("allowed_schemes", ["http", "https"])))
    return await call_next(request)

@app.get("/health")
async def health():
    return {"ok": True, "uptime_s": round(time.time() - START, 3), "pool_size": inner.page_pool.qsize() if inner.page_pool else 0, "tasks_cached": len(inner.results), "workers": browser_cfg.get("workers", 1), "pages_per_worker": browser_cfg.get("pages_per_worker", 1)}

@app.get("/stats")
async def stats():
    statuses = {}
    for r in inner.results.values():
        statuses[r.get("status", "unknown")] = statuses.get(r.get("status", "unknown"), 0) + 1
    return {"tasks_cached": len(inner.results), "statuses": statuses, "pool_size": inner.page_pool.qsize()}
