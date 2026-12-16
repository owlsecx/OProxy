from __future__ import annotations

from .colour_design_system import C, c
from .core_checker import check_proxy
from .export_engine import ask_export
from .proxy_parser import parse_proxy
from .result_printer import print_result_full
from .utilities import get_my_ip, print_header
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# MODULE 1 — SINGLE PROXY CHECK
# ═══════════════════════════════════════════════════════════════


def module_single():
    print_header("CHECK SINGLE PROXY", "Full analysis — anonymity, geo, speed, type")

    print(c("  Accepted formats:", C.DIM))
    print(c("    host:port  |  socks5://host:port  |  http://user:pass@host:port", C.DIM))
    print()

    raw = input(c("  [»] Enter proxy: ", C.CYAN)).strip()
    proxy_info = parse_proxy(raw)
    if not proxy_info:
        print(c("\n  [✘] Invalid proxy format.", C.RED))
        return

    print(c(f"\n  [*] Target: {proxy_info['host']}:{proxy_info['port']} [{proxy_info['type'].upper()}]", C.YELLOW))

    if not gs.MY_IP:
        print(c("  [*] Detecting your real IP...", C.DIM))
        gs.MY_IP = get_my_ip()
        print(c(f"  [*] Your IP: {gs.MY_IP}", C.DIM))

    print(c("  [*] Checking...\n", C.DIM))
    result = check_proxy(proxy_info, real_ip=gs.MY_IP, detect_anon=True)
    if result is None:
        print(c("  [!] Check interrupted.", C.YELLOW))
        return

    print_result_full(result)
    ask_export([result], "oproxy_single")
