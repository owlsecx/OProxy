from __future__ import annotations

import json
import os

from .colour_design_system import C, c
from .export_engine import ask_export
from .result_printer import print_result_row
from .utilities import print_header

# ═══════════════════════════════════════════════════════════════
# MODULE 4 — FILTER & SORT
# ═══════════════════════════════════════════════════════════════


def module_filter():
    print_header("FILTER & SORT RESULTS", "Load a JSON result file and apply advanced filters")

    path = input(c("  [»] JSON results file path: ", C.CYAN)).strip()
    if not path:
        return
    if not os.path.isfile(path):
        print(c(f"  [✘] File not found: {path}", C.RED))
        return

    try:
        with open(path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        proxies = raw_data.get("proxies", raw_data) if isinstance(raw_data, dict) else raw_data
        if not isinstance(proxies, list):
            raise ValueError("Cannot find proxy list in file.")
    except Exception as e:
        print(c(f"  [✘] Failed to load file: {e}", C.RED))
        return

    print(c(f"\n  [✔] Loaded {len(proxies)} proxy records\n", C.GREEN))

    while True:
        print(c("  Filter & Sort Options:", C.CYAN + C.BOLD))
        opts = [
            ("1",  "Alive only"),
            ("2",  "Dead only"),
            ("3",  "By type        (HTTP/HTTPS/SOCKS4/SOCKS5)"),
            ("4",  "By anonymity   (elite/anonymous/transparent)"),
            ("5",  "By country     (country code, e.g. US)"),
            ("6",  "By max latency (ms threshold)"),
            ("7",  "By speed label (blazing/fast/moderate/slow)"),
            ("8",  "Sort by latency (fastest first)"),
            ("9",  "Sort by country"),
            ("10", "Elite + Alive only"),
            ("11", "Multi-filter   (type + anonymity + country)"),
            ("0",  "Back to main menu"),
        ]
        for num, desc in opts:
            clr = C.RED if num == "0" else C.GREEN
            print(f"  {c(f'[{num}]', clr)}  {desc}")
        print()

        choice = input(c("  [»] Select filter: ", C.YELLOW)).strip()
        filtered = proxies[:]

        if choice == "0":
            return
        elif choice == "1":
            filtered = [p for p in proxies if p.get("status") == "ALIVE"]
        elif choice == "2":
            filtered = [p for p in proxies if p.get("status") == "DEAD"]
        elif choice == "3":
            pt = input(c("  Type (http/https/socks4/socks5): ", C.CYAN)).strip().lower()
            filtered = [p for p in proxies if p.get("type","").lower() == pt]
        elif choice == "4":
            an = input(c("  Anonymity (elite/anonymous/transparent): ", C.CYAN)).strip().lower()
            filtered = [p for p in proxies if p.get("anonymity","").lower() == an]
        elif choice == "5":
            cc = input(c("  Country code (e.g. US, DE, FR): ", C.CYAN)).strip().upper()
            filtered = [p for p in proxies if p.get("country_code","").upper() == cc]
        elif choice == "6":
            try:
                ml = int(input(c("  Max latency (ms): ", C.CYAN)).strip())
                filtered = [p for p in proxies if p.get("status")=="ALIVE"
                            and p.get("latency_ms") and p["latency_ms"] <= ml]
            except ValueError:
                print(c("  [✘] Invalid number.", C.RED))
                continue
        elif choice == "7":
            sl = input(c("  Speed label (blazing/fast/moderate/slow/crawling): ", C.CYAN)).strip().lower()
            filtered = [p for p in proxies if (p.get("speed_label") or "").lower() == sl]
        elif choice == "8":
            filtered = sorted([p for p in proxies if p.get("status")=="ALIVE" and p.get("latency_ms")],
                              key=lambda x: x["latency_ms"])
        elif choice == "9":
            filtered = sorted(proxies, key=lambda x: x.get("country","zzz"))
        elif choice == "10":
            filtered = [p for p in proxies if p.get("status")=="ALIVE" and p.get("anonymity")=="elite"]
        elif choice == "11":
            pt   = input(c("  Type (leave blank to skip): ", C.CYAN)).strip().lower()
            an   = input(c("  Anonymity (leave blank to skip): ", C.CYAN)).strip().lower()
            cc   = input(c("  Country code (leave blank to skip): ", C.CYAN)).strip().upper()
            filtered = [p for p in proxies
                        if (not pt or p.get("type","").lower() == pt)
                        and (not an or p.get("anonymity","").lower() == an)
                        and (not cc or p.get("country_code","").upper() == cc)]
        else:
            print(c("  [✘] Invalid choice.", C.RED))
            continue

        print(c(f"\n  [✔] {len(filtered)} proxies match filter\n", C.GREEN))

        if not filtered:
            print(c("  [!] No results for this filter.\n", C.YELLOW))
            continue

        print_result_row({"host":"","port":"","status":"","type":"","anonymity":"",
                          "latency_ms":None,"country_code":"","speed_label":""},
                         show_header=True)
        for r in filtered[:100]:
            print_result_row(r)
        if len(filtered) > 100:
            print(c(f"\n  ... and {len(filtered)-100} more. Export to see all.", C.DIM))

        ask_export(filtered, "oproxy_filtered")
        print()
