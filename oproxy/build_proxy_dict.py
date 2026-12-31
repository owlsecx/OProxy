from __future__ import annotations

# ═══════════════════════════════════════════════════════════════
# BUILD REQUESTS PROXY DICT
# ═══════════════════════════════════════════════════════════════


def build_requests_proxy(proxy_info):
    host  = proxy_info["host"]
    port  = proxy_info["port"]
    ptype = proxy_info.get("type", "http").lower()
    user  = proxy_info.get("user", "")
    pwd   = proxy_info.get("password", "")
    auth  = f"{user}:{pwd}@" if user and pwd else ""
    scheme = ptype if ptype in ("socks4", "socks5") else "http"
    url = f"{scheme}://{auth}{host}:{port}"
    return {"http": url, "https": url}
