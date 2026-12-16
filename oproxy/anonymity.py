from __future__ import annotations

from .build_proxy_dict import build_requests_proxy
from .constants_config import ANONYMITY_HEADERS
from .deps import requests
from .global_state import session_config
from .utilities import random_ua

# ═══════════════════════════════════════════════════════════════
# ANONYMITY DETECTOR
# ═══════════════════════════════════════════════════════════════


def detect_anonymity(proxy_info, real_ip, timeout=8):
    if not session_config.get("detect_anon", True):
        return "unknown"
    try:
        proxies_dict = build_requests_proxy(proxy_info)
        r = requests.get(
            "http://httpbin.org/headers",
            proxies=proxies_dict,
            timeout=timeout,
            headers={"User-Agent": random_ua()}
        )
        data = r.json().get("headers", {})
        all_vals = " ".join(str(v) for v in data.values())

        if real_ip and real_ip != "Unknown" and real_ip in all_vals:
            return "transparent"

        for h in ANONYMITY_HEADERS:
            variants = [h, h.replace("-", "_"), h.upper(), h.lower(), h.title()]
            for v in variants:
                if v in data:
                    return "anonymous"

        return "elite"
    except Exception:
        return "unknown"
