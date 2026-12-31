from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import time

from .colour_design_system import C, c
from .constants_config import MAX_THREADS
from .core_checker import check_proxy
from .export_engine import ask_export
from .global_state import check_lock, session_config
from .progress_bar import ProgressBar
from .proxy_parser import parse_proxy
from .result_printer import print_result_row
from .utilities import get_flag, get_my_ip, print_header
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# MODULE 2 — BULK CHECK
# ═══════════════════════════════════════════════════════════════


def module_bulk():
    gs._interrupt_flag = False
    print_header("BULK PROXY CHECKER", "Thread-powered — file input with live stats")

    path = input(c("  [»] Proxy list file path: ", C.CYAN)).strip()
    if not path:
        return
    if not os.path.isfile(path):
        print(c(f"  [✘] File not found: {path}", C.RED))
        return

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]

    proxies = [parse_proxy(l) for l in lines]
    proxies = [p for p in proxies if p]

    if not proxies:
        print(c("  [✘] No valid proxies found in file.", C.RED))
        return

    print(c(f"\n  [✔] Loaded {len(proxies)} valid proxies from {len(lines)} lines", C.GREEN))
    print()

    # Thread config
    try:
        tn = input(c(f"  [»] Threads (1–{MAX_THREADS}, default {session_config['threads']}): ", C.YELLOW)).strip()
        threads_n = int(tn) if tn else session_config["threads"]
        threads_n = max(1, min(MAX_THREADS, threads_n))
    except ValueError:
        threads_n = session_config["threads"]

    # Timeout config
    try:
        to = input(c(f"  [»] Timeout seconds (default {session_config['timeout']}): ", C.YELLOW)).strip()
        timeout = int(to) if to else session_config["timeout"]
    except ValueError:
        timeout = session_config["timeout"]

    # Anonymity detection
    detect = input(c("  [»] Detect anonymity? Slower but detailed (Y/N, default Y): ", C.YELLOW)).strip().upper()
    detect_anon = detect != "N"

    if not gs.MY_IP:
        print(c("\n  [*] Detecting your real IP...", C.DIM))
        gs.MY_IP = get_my_ip()

    print()
    print(c(f"  [*] Threads   : {threads_n}", C.DIM))
    print(c(f"  [*] Timeout   : {timeout}s", C.DIM))
    print(c(f"  [*] Your IP   : {gs.MY_IP}", C.DIM))
    print(c(f"  [*] Anon check: {'Yes' if detect_anon else 'No'}", C.DIM))
    print()
    print(c("  [CTRL+C to stop early and save results]\n", C.YELLOW))

    gs.bulk_results = []
    gs.live_stats   = {"alive": 0, "dead": 0, "timeout": 0, "total": 0}

    print_result_row({"host":"","port":"","status":"","type":"","anonymity":"",
                      "latency_ms":None,"country_code":"","speed_label":""},
                     show_header=True)

    gs.checking = True
    pbar  = ProgressBar(len(proxies), label="Checking")
    start = time.time()

    def worker(proxy_info):
        if gs._interrupt_flag:
            return
        result = check_proxy(proxy_info, real_ip=gs.MY_IP, detect_anon=detect_anon, timeout=timeout)
        if result is None:
            return
        with check_lock:
            gs.bulk_results.append(result)
            s = result["status"]
            gs.live_stats["total"] += 1
            if s == "ALIVE":    gs.live_stats["alive"]   += 1
            elif s == "TIMEOUT": gs.live_stats["timeout"] += 1
            else:               gs.live_stats["dead"]    += 1
        print_result_row(result)
        pbar.update(1)

    try:
        with ThreadPoolExecutor(max_workers=threads_n) as executor:
            futures = {executor.submit(worker, p): p for p in proxies}
            for future in as_completed(futures):
                if gs._interrupt_flag:
                    break
                try:
                    future.result()
                except Exception:
                    pass
    except KeyboardInterrupt:
        gs._interrupt_flag = True
        print(c("\n\n  [!] Interrupted — saving partial results...", C.YELLOW))

    gs.checking = False
    pbar.done()
    elapsed = round(time.time() - start, 2)

    alive   = [r for r in gs.bulk_results if r["status"] == "ALIVE"]
    dead    = [r for r in gs.bulk_results if r["status"] == "DEAD"]
    timed   = [r for r in gs.bulk_results if r["status"] == "TIMEOUT"]
    latencies = [r["latency_ms"] for r in alive if r.get("latency_ms")]
    avg_lat = round(sum(latencies) / max(len(latencies), 1)) if latencies else 0
    min_lat = min(latencies) if latencies else 0
    max_lat_v = max(latencies) if latencies else 0

    print()
    print(c("  ╔══════════════════════════════════════════════════════════╗", C.CYAN))
    print(c("  ║", C.CYAN) + c("                    SESSION SUMMARY                       ", C.BOLD + C.WHITE) + c("║", C.CYAN))
    print(c("  ╠══════════════════════════════════════════════════════════╣", C.CYAN))
    summary_rows = [
        ("Total Checked",  str(len(gs.bulk_results)),           C.WHITE),
        ("Alive",          str(len(alive)),                  C.GREEN + C.BOLD),
        ("Dead",           str(len(dead)),                   C.RED),
        ("Timeout",        str(len(timed)),                  C.YELLOW),
        ("Success Rate",   f"{round(len(alive)/max(len(gs.bulk_results),1)*100,1)}%", C.CYAN),
        ("Avg Latency",    f"{avg_lat}ms",                   C.WHITE),
        ("Min Latency",    f"{min_lat}ms",                   C.LIME),
        ("Max Latency",    f"{max_lat_v}ms",                 C.RED),
        ("Countries",      str(len(set(r.get('country_code','') for r in alive))), C.CYAN),
        ("Time Elapsed",   f"{elapsed}s",                    C.WHITE),
    ]
    for lbl, val, clr in summary_rows:
        row = c(f"  {lbl:<20}", C.CYAN) + c(val, clr)
        raw = len(lbl) + 2 + len(val) + 2
        print(c("  ║", C.CYAN) + row + " " * max(0, 58 - raw) + c("║", C.CYAN))
    print(c("  ╚══════════════════════════════════════════════════════════╝", C.CYAN))

    # Country breakdown
    if alive:
        cc_counts = Counter(r.get("country","Unknown") for r in alive)
        print()
        print(c("  Top Countries:", C.CYAN + C.BOLD))
        for country, cnt in cc_counts.most_common(8):
            cc    = next((r.get("country_code","") for r in alive if r.get("country") == country), "")
            flag  = get_flag(cc)
            bar_w = int(cnt / max(cc_counts.most_common(1)[0][1], 1) * 20)
            bar   = c("█" * bar_w, C.CYAN) + c("░" * (20-bar_w), C.DIM)
            print(f"  {flag} {c(country[:20], C.WHITE):<22} {bar} {c(str(cnt), C.YELLOW)}")

    ask_export(gs.bulk_results, "oproxy_bulk")
