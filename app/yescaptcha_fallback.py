"""YesCaptcha Turnstile fallback (tier 3).

Used when both the local Camoufox browser solver AND 2captcha fail.
YesCaptcha uses an anti-captcha / CapSolver-compatible JSON API
(createTask / getTaskResult).

Supports multiple client keys (primary + backups) tried in order, so a
single exhausted/blocked key doesn't kill the fallback.

Dependency-light (httpx only), fully async.
"""
from __future__ import annotations

import asyncio
import os
import httpx
from loguru import logger

YESCAPTCHA_BASE = "https://api.yescaptcha.com"


def get_yescaptcha_keys(cfg: dict | None = None) -> list[str]:
    """Resolve YesCaptcha client keys.

    Env YESCAPTCHA_API_KEY (comma-separated for multiple) wins over
    config. Falls back to config 'yescaptcha.api_keys' (list) or
    'yescaptcha.api_key' (single).
    """
    keys: list[str] = []
    env = os.getenv("YESCAPTCHA_API_KEY", "")
    if env:
        keys = [k.strip() for k in env.split(",") if k.strip()]
    elif cfg:
        yc = cfg.get("yescaptcha", {}) or {}
        raw = yc.get("api_keys") or yc.get("api_key") or []
        if isinstance(raw, str):
            keys = [raw.strip()] if raw.strip() else []
        elif isinstance(raw, list):
            keys = [str(k).strip() for k in raw if str(k).strip()]
    return keys


async def _solve_with_key(
    client_key: str,
    sitekey: str,
    pageurl: str,
    action: str | None = None,
    cdata: str | None = None,
    poll_timeout: int = 120,
) -> str | None:
    """Solve one Turnstile challenge with a single YesCaptcha key."""
    task: dict = {
        "type": "TurnstileTaskProxyless",
        "websiteURL": pageurl,
        "websiteKey": sitekey,
    }
    if action:
        task["action"] = action
    if cdata:
        task["data"] = cdata

    try:
        async with httpx.AsyncClient(timeout=30) as s:
            create = await s.post(
                f"{YESCAPTCHA_BASE}/createTask",
                json={"clientKey": client_key, "task": task},
            )
            cj = create.json()
            if cj.get("errorId") not in (0, None):
                logger.warning(f"[yescaptcha] createTask error: {cj.get('errorCode')} {cj.get('errorDescription')}")
                return None
            task_id = cj.get("taskId")
            if not task_id:
                logger.warning(f"[yescaptcha] createTask no taskId: {cj}")
                return None
            logger.info(f"[yescaptcha] task created id={task_id}, polling...")

            deadline = asyncio.get_event_loop().time() + poll_timeout
            while asyncio.get_event_loop().time() < deadline:
                await asyncio.sleep(5)
                res = await s.post(
                    f"{YESCAPTCHA_BASE}/getTaskResult",
                    json={"clientKey": client_key, "taskId": task_id},
                )
                rj = res.json()
                if rj.get("errorId") not in (0, None):
                    logger.warning(f"[yescaptcha] getTaskResult error: {rj.get('errorCode')}")
                    return None
                status = rj.get("status")
                if status == "ready":
                    sol = rj.get("solution", {}) or {}
                    token = sol.get("token") or sol.get("gRecaptchaResponse")
                    if token:
                        logger.success(f"[yescaptcha] solved id={task_id}")
                        return token
                    logger.warning(f"[yescaptcha] ready but no token: {sol}")
                    return None
                # status == "processing" → keep polling
            logger.warning("[yescaptcha] poll timeout")
            return None
    except Exception as e:
        logger.error(f"[yescaptcha] exception: {e}")
        return None


async def solve_turnstile_yescaptcha(
    client_keys: list[str],
    sitekey: str,
    pageurl: str,
    action: str | None = None,
    cdata: str | None = None,
    poll_timeout: int = 120,
) -> str | None:
    """Try each YesCaptcha key in order until one solves or all fail."""
    for i, key in enumerate(client_keys, 1):
        logger.info(f"[yescaptcha] trying key {i}/{len(client_keys)}")
        token = await _solve_with_key(key, sitekey, pageurl, action, cdata, poll_timeout)
        if token:
            return token
    return None
