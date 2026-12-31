from __future__ import annotations

import re

from .colour_design_system import C, c
from .global_state import print_lock
from .utilities import anon_color, get_flag, speed_color

# ═══════════════════════════════════════════════════════════════
# RESULT PRINTER
# ═══════════════════════════════════════════════════════════════


def print_result_row(r, show_header=False):
    if show_header:
        h = c(f"  {'STATUS':<13} {'HOST:PORT':<28} {'TYPE':<8} {'ANON':<14} {'LATENCY':<12} {'SPEED':<10} {'GEO'}", C.DIM)
        print(h)
        print(c("  " + "─" * 90, C.DIM))

    status = r.get("status", "DEAD")
    if status == "ALIVE":
        status_str = c("[✔ ALIVE  ]", C.GREEN + C.BOLD)
    elif status == "TIMEOUT":
        status_str = c("[⏱ TIMEOUT]", C.YELLOW + C.BOLD)
    else:
        status_str = c("[✘ DEAD   ]", C.RED + C.DIM)

    anon    = r.get("anonymity", "unknown")
    anon_s  = c(f"{anon:<13}", anon_color(anon))

    latency = r.get("latency_ms")
    lat_s   = c(f"{latency}ms", speed_color(latency)) if latency else c("  —  ", C.DIM)

    speed   = r.get("speed_label") or ""
    speed_s = c(f"{speed:<10}", speed_color(latency))

    cc      = r.get("country_code", "")
    flag    = get_flag(cc)
    geo_s   = c(f"{flag}{cc}", C.CYAN) if cc else c("—", C.DIM)

    ptype   = c(f"{r.get('type','http').upper():<8}", C.MAGENTA)
    hp      = c(f"{r['host']}:{r['port']}", C.WHITE)

    with print_lock:
        print(f"  {status_str} {hp:<27} {ptype} {anon_s} {lat_s:<12} {speed_s} {geo_s}")


def print_result_full(r):
    """Detailed single-proxy result panel."""
    W = 60
    print()
    print(c("  ╔" + "═"*W + "╗", C.CYAN))
    title = " PROXY CHECK RESULT "
    pad   = (W - len(title)) // 2
    print(c("  ║", C.CYAN) + " "*pad + c(title, C.BOLD + C.WHITE) + " "*(W-len(title)-pad) + c("║", C.CYAN))
    print(c("  ╠" + "═"*W + "╣", C.CYAN))

    status = r.get("status", "DEAD")
    status_clr = C.GREEN if status == "ALIVE" else C.YELLOW if status == "TIMEOUT" else C.RED

    fields = [
        ("Proxy",       c(f"{r['host']}:{r['port']}", C.WHITE + C.BOLD)),
        ("Type",        c(r.get("type","http").upper(), C.MAGENTA + C.BOLD)),
        ("Status",      c(status, status_clr + C.BOLD)),
        ("Latency",     c(f"{r.get('latency_ms')}ms", speed_color(r.get('latency_ms'))) if r.get("latency_ms") else c("—", C.DIM)),
        ("Speed",       c((r.get("speed_label") or "—").title(), speed_color(r.get("latency_ms")))),
        ("Anonymity",   c(r.get("anonymity","unknown").title(), anon_color(r.get("anonymity","unknown")) + C.BOLD)),
        ("Proxy IP",    c(r.get("proxy_ip","—"), C.CYAN)),
        ("Country",     c(f"{get_flag(r.get('country_code',''))} {r.get('country','—')}", C.CYAN)),
        ("City",        c(r.get("city","—"), C.WHITE)),
        ("Region",      c(r.get("region","—"), C.WHITE)),
        ("ISP",         c(r.get("isp","—"), C.WHITE)),
        ("Org",         c(r.get("org","—"), C.DIM)),
        ("Timezone",    c(r.get("timezone","—"), C.DIM)),
        ("Checked At",  c(r.get("checked_at","—"), C.DIM)),
    ]

    for key, val in fields:
        clean_key   = c(f"  {key:<14}:", C.CYAN)
        clean_val   = val
        raw_val_len = len(re.sub(r'\033\[[0-9;]*m', '', val))
        raw_key_len = 18
        pad         = W - raw_key_len - raw_val_len - 1
        print(c("  ║", C.CYAN) + clean_key + " " + clean_val + " "*max(pad,0) + c("║", C.CYAN))

    print(c("  ╚" + "═"*W + "╝", C.CYAN))
