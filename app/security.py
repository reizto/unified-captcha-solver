from __future__ import annotations
from urllib.parse import urlparse
import ipaddress, socket
from fastapi import HTTPException, Request

PRIVATE_HOSTS = {"localhost"}

def verify_api_key(request: Request, configured_key: str = ""):
    if not configured_key:
        return
    got = request.headers.get("x-api-key") or request.headers.get("authorization", "").removeprefix("Bearer ").strip()
    if got != configured_key:
        raise HTTPException(status_code=401, detail="invalid API key")

def validate_target_url(url: str, allow_private: bool = False, schemes=("http", "https")):
    try:
        u = urlparse(url)
    except Exception:
        raise HTTPException(status_code=400, detail="invalid url")
    if u.scheme not in schemes or not u.netloc:
        raise HTTPException(status_code=400, detail="url must be absolute http(s)")
    if allow_private:
        return
    host = (u.hostname or "").lower()
    if host in PRIVATE_HOSTS:
        raise HTTPException(status_code=400, detail="private target host blocked")
    try:
        infos = socket.getaddrinfo(host, None)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast:
                raise HTTPException(status_code=400, detail="private target IP blocked")
    except HTTPException:
        raise
    except Exception:
        pass
