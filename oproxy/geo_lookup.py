from __future__ import annotations

import threading

from .deps import requests
from .global_state import session_config

# ═══════════════════════════════════════════════════════════════
# GEO LOOKUP  (with caching)
# ═══════════════════════════════════════════════════════════════


_geo_cache = {}
_geo_lock  = threading.Lock()

def geo_lookup(ip):
    if not session_config.get("auto_geo", True):
        return {}
    if not ip or ip == "Unknown":
        return {}
    with _geo_lock:
        if ip in _geo_cache:
            return _geo_cache[ip]
    try:
        r = requests.get(
            f"http://ip-api.com/json/{ip}?fields=status,country,countryCode,regionName,city,isp,org,timezone,lat,lon",
            timeout=5
        )
        d = r.json()
        if d.get("status") == "success":
            result = {
                "country":      d.get("country", ""),
                "country_code": d.get("countryCode", ""),
                "city":         d.get("city", ""),
                "region":       d.get("regionName", ""),
                "isp":          d.get("isp", ""),
                "org":          d.get("org", ""),
                "timezone":     d.get("timezone", ""),
                "lat":          d.get("lat", ""),
                "lon":          d.get("lon", ""),
            }
            with _geo_lock:
                _geo_cache[ip] = result
            return result
    except Exception:
        pass
    return {}
