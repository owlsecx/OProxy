from __future__ import annotations

from datetime import datetime
import time

from .anonymity import detect_anonymity
from .build_proxy_dict import build_requests_proxy
from .constants_config import DEFAULT_TIMEOUT, TEST_URLS
from .deps import requests
from .geo_lookup import geo_lookup
from .global_state import session_config
from .utilities import get_speed_label, make_session
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# CORE PROXY CHECKER
# ═══════════════════════════════════════════════════════════════


def check_proxy(proxy_info, real_ip=None, detect_anon=True, timeout=None):
    if gs._interrupt_flag:
        return None

    timeout = timeout or session_config.get("timeout", DEFAULT_TIMEOUT)
    host    = proxy_info["host"]
    port    = proxy_info["port"]
    ptype   = proxy_info.get("type", "http")

    result = {
        "host":         host,
        "port":         port,
        "type":         ptype,
        "status":       "DEAD",
        "latency_ms":   None,
        "speed_label":  None,
        "anonymity":    "unknown",
        "country":      "",
        "country_code": "",
        "city":         "",
        "region":       "",
        "isp":          "",
        "org":          "",
        "timezone":     "",
        "lat":          "",
        "lon":          "",
        "proxy_ip":     "",
        "error":        "",
        "checked_at":   datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    retries = session_config.get("retries", 1)
    for attempt in range(retries + 1):
        if gs._interrupt_flag:
            break
        try:
            proxies_dict = build_requests_proxy(proxy_info)
            sess = make_session(retries=0)
            start = time.time()
            r = sess.get(
                TEST_URLS[0],
                proxies=proxies_dict,
                timeout=timeout,
                verify=False
            )
            elapsed = round((time.time() - start) * 1000)

            if r.status_code == 200:
                result["status"]      = "ALIVE"
                result["latency_ms"]  = elapsed
                result["speed_label"] = get_speed_label(elapsed)

                try:
                    proxy_ip = r.json().get("origin", host).split(",")[0].strip()
                except Exception:
                    proxy_ip = host
                result["proxy_ip"] = proxy_ip

                if session_config.get("auto_geo", True):
                    geo = geo_lookup(proxy_ip)
                    result.update(geo)

                if detect_anon and real_ip and session_config.get("detect_anon", True):
                    result["anonymity"] = detect_anonymity(proxy_info, real_ip, timeout)

                break
            else:
                result["status"] = "DEAD"
                result["error"]  = f"HTTP {r.status_code}"

        except requests.exceptions.ConnectTimeout:
            result["status"] = "TIMEOUT"
            result["error"]  = "ConnectTimeout"
        except requests.exceptions.ProxyError as e:
            result["status"] = "DEAD"
            result["error"]  = "ProxyError"
        except requests.exceptions.ConnectionError as e:
            result["status"] = "DEAD"
            result["error"]  = "ConnectionError"
        except Exception as e:
            result["status"] = "DEAD"
            result["error"]  = str(e)[:60]

        if attempt < retries and result["status"] != "ALIVE":
            time.sleep(0.5)

    return result
