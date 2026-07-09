"""2captcha Turnstile fallback (tier 2).

Used when the local Camoufox browser solver fails to produce a
cf-turnstile-response token. Uses the modern JSON API v2
(createTask / getTaskResult) — the legacy in.php/res.php GET API is
deprecated for Turnstile and returns ERROR_BAD_PARAMETERS.

Supports Cloudflare Challenge-page params (action / data / pagedata)
when available. Dependency-light (httpx only), fully async.
"""
from __future__ import annotations

import asyncio
import os
import httpx
from loguru import logger

TWOCAPTCHA_BASE = "https://api.2captcha.com"


def get_twocaptcha_key(cfg: dict | None = None) -> str | None:
    """Resolve 2captcha API key. Env TWOCAPTCHA_API_KEY wins over config."""
    key = os.getenv("TWOCAPTCHA_API_KEY", "").strip()
    if key:
        return key
    if cfg:
        tc = cfg.get("twocaptcha", {}) or {}
        raw = tc.get("api_key")
        if raw and str(raw).strip():
            return str(raw).strip()
    return None


async def solve_turnstile_2captcha(
    api_key: str,
    sitekey: str,
    pageurl: str,
    action: str | None = None,
    cdata: str | None = None,
    pagedata: str | None = None,
    poll_timeout: int = 120,
) -> str | None:
    """Solve Turnstile via 2captcha JSON API v2.

    Returns the cf-turnstile-response token, or None on failure.
    """
    task: dict = {
        "type": "TurnstileTaskProxyless",
        "websiteURL": pageurl,
        "websiteKey": sitekey,
    }
    # Challenge-page params (optional — only for CF Challenge, not standalone)
    if action:
        task["action"] = action
    if cdata:
        task["data"] = cdata
    if pagedata:
        task["pagedata"] = pagedata

    try:
        async with httpx.AsyncClient(timeout=30) as s:
            create = await s.post(
                f"{TWOCAPTCHA_BASE}/createTask",
                json={"clientKey": api_key, "task": task},
            )
            cj = create.json()
            if cj.get("errorId") not in (0, None):
                logger.warning(
                    f"[2captcha] createTask error: {cj.get('errorCode')} "
                    f"{cj.get('errorDescription')}"
                )
                return None
            task_id = cj.get("taskId")
            if not task_id:
                logger.warning(f"[2captcha] createTask no taskId: {cj}")
                return None
            logger.info(f"[2captcha] task created id={task_id}, polling...")

            deadline = asyncio.get_event_loop().time() + poll_timeout
            while asyncio.get_event_loop().time() < deadline:
                await asyncio.sleep(5)
                res = await s.post(
                    f"{TWOCAPTCHA_BASE}/getTaskResult",
                    json={"clientKey": api_key, "taskId": task_id},
                )
                rj = res.json()
                if rj.get("errorId") not in (0, None):
                    logger.warning(f"[2captcha] getTaskResult error: {rj.get('errorCode')}")
                    return None
                status = rj.get("status")
                if status == "ready":
                    sol = rj.get("solution", {}) or {}
                    token = sol.get("token") or sol.get("gRecaptchaResponse")
                    if token:
                        logger.success(f"[2captcha] solved id={task_id}")
                        return token
                    logger.warning(f"[2captcha] ready but no token: {sol}")
                    return None
                # status == "processing" → keep polling
            logger.warning("[2captcha] poll timeout")
            return None
    except Exception as e:
        logger.error(f"[2captcha] exception: {e}")
        return None
