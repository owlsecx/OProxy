from __future__ import annotations

import json

from .colour_design_system import C, c

# ═══════════════════════════════════════════════════════════════
# COMPARISON OF TWO RESULT FILES
# ═══════════════════════════════════════════════════════════════

CHANGE_LEVEL = {"died": "high", "slower": "medium", "less anonymous": "medium", "other exit": "info",
                "alive again": "low", "new": "low", "faster": "low", "more anonymous": "low", "not checked": "info"}
_ANON = {"transparent": 0, "anonymous": 1, "elite": 2}


def load_results(path):
    """The proxies of a saved JSON file; raises ValueError / OSError."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except ValueError:
        raise ValueError(f"{path}: not valid JSON") from None
    data = data.get("proxies") if isinstance(data, dict) else data
    if not isinstance(data, list) or not all(isinstance(p, dict) and "host" in p and "port" in p for p in data):
        raise ValueError(f"{path}: not a result file of OProxy")
    return data


def _text(p):
    if p is None:
        return "–"
    if p.get("status") != "ALIVE":
        return p.get("status", "DEAD")
    return f"{p.get('latency_ms')} ms, {p.get('anonymity', 'unknown')}, {p.get('proxy_ip') or '?'}"


def compare_results(old, new):
    """What changed; times count from half a second and a factor of 1.5."""
    key = lambda p: (p.get("type", "http"), str(p["host"]).lower(), int(p["port"]))
    a, b = {key(p): p for p in old}, {key(p): p for p in new}
    out = []
    for k in list(a) + [k for k in b if k not in a]:
        x, y = a.get(k), b.get(k)
        was, now = x is not None and x.get("status") == "ALIVE", y is not None and y.get("status") == "ALIVE"
        found = []
        if y is None:
            found = ["not checked"] if was else []
        elif was != now:
            found = ["died" if was else "new" if x is None else "alive again"]
        elif was and now:
            s, t = x.get("latency_ms") or 0, y.get("latency_ms") or 0
            if abs(s - t) >= 500 and max(s, t) >= 1.5 * min(s, t):
                found.append("slower" if t > s else "faster")
            p, q = _ANON.get(x.get("anonymity")), _ANON.get(y.get("anonymity"))
            if p is not None and q is not None and p != q:
                found.append("less anonymous" if q < p else "more anonymous")
            if x.get("proxy_ip") and y.get("proxy_ip") and x["proxy_ip"] != y["proxy_ip"]:
                found.append("other exit")
        out += [{"change": f, "proxy": f"{k[0]}://{k[1]}:{k[2]}", "before": _text(x), "now": _text(y)} for f in found]
    order = list(CHANGE_LEVEL)
    return sorted(out, key=lambda d: (order.index(d["change"]), d["proxy"]))


def print_changes(changes):
    if not changes:
        print(c("  [✔] No changes.", C.GREEN))
        return
    colour = {"high": C.RED, "medium": C.YELLOW, "low": C.GREEN}
    for d in changes:
        print("  " + c(f"{d['change']:<15}", colour.get(CHANGE_LEVEL[d["change"]], C.CYAN))
              + f"{d['proxy']:<34} {d['before']}  →  {d['now']}")
    print(c(f"\n  {len(changes)} change(s)", C.DIM))
