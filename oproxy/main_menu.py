from __future__ import annotations

from .module_compare import module_compare
import sys
import time

from .banner_help import banner, show_help
from .colour_design_system import C, c
from .constants_config import PROXY_SOURCES, WEBSITE
from .module_bulk import module_bulk
from .module_fetch import module_fetch
from .module_filter import module_filter
from .module_settings import module_settings
from .module_single import module_single
from .module_stats import module_stats
from .utilities import clear, pause
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# MAIN MENU
# ═══════════════════════════════════════════════════════════════


def main_menu():
    while True:
        clear()
        banner()

        alive_count = sum(1 for r in gs.bulk_results if r.get("status") == "ALIVE")
        if gs.bulk_results:
            print(c(f"  Session: {len(gs.bulk_results)} checked, {alive_count} alive  ", C.DIM + C.GREEN), end="")
            print(c(f"[Stats: press 5]\n", C.DIM))

        menu_items = [
            ("1", "Check Single Proxy",  "Full analysis — anonymity · geo · speed"),
            ("2", "Bulk Check",          "Thread-powered file check with live stats"),
            ("3", "Fetch Free Proxies",  f"Pull from {len(PROXY_SOURCES)} live internet sources"),
            ("4", "Filter & Sort",       "Advanced filter on saved JSON results"),
            ("5", "Statistics",          "Session dashboard — countries · speed · type"),
            ("6", "Settings",            "Threads · timeout · output dir · toggles"),
            ("7", "Compare Results",     "Two JSON files — died · new · slower"),
        ]

        for num, name, desc in menu_items:
            print(f"  {c(f'[{num}]', C.GREEN)}  {c(name, C.WHITE + C.BOLD):<26}  {c(desc, C.DIM)}")

        print()
        print(f"  {c('[H]', C.YELLOW)}  {c('Help', C.WHITE):<26}  {c('Full usage guide', C.DIM)}")
        print(f"  {c('[0]', C.RED)}  {c('Exit', C.WHITE)}")
        print()
        print(c("  ─────────────────────────────────────────────────────────", C.DIM + C.CYAN))

        choice = input(c("\n  [»] Select option: ", C.YELLOW)).strip().upper()

        if choice == "0":
            print(c(f"\n  [✔] Thank you for using OProxy — {WEBSITE}\n", C.GREEN + C.BOLD))
            sys.exit(0)
        elif choice == "H":
            clear(); banner(); show_help(); pause()
        elif choice == "1":
            module_single(); pause()
        elif choice == "2":
            module_bulk(); pause()
        elif choice == "3":
            module_fetch(); pause()
        elif choice == "4":
            module_filter(); pause()
        elif choice == "5":
            module_stats(); pause()
        elif choice == "6":
            module_settings(); pause()
        elif choice == "7":
            module_compare(); pause()
        else:
            print(c("  [✘] Invalid option. Press H for help.", C.RED))
            time.sleep(1)
