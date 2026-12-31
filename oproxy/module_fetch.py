from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from .colour_design_system import C, c
from .constants_config import FETCH_LIMIT, MAX_THREADS, PROXY_SOURCES
from .core_checker import check_proxy
from .deps import requests
from .export_engine import ask_export
from .global_state import check_lock, session_config
from .progress_bar import ProgressBar
from .proxy_parser import parse_proxy
from .result_printer import print_result_row
from .utilities import get_my_ip, get_stamp, output_path, print_header, random_ua, resolve_output_dir
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# MODULE 3 — FETCH FREE PROXIES
# ═══════════════════════════════════════════════════════════════


def module_fetch():
    gs._interrupt_flag = False
    print_header("FETCH FREE PROXIES", f"{len(PROXY_SOURCES)} live sources — deduplicated & validated")

    print(c(f"  {'#':<4} {'Source Name':<34} {'Type':<8} {'Status'}", C.DIM))
    print(c("  " + "─" * 65, C.DIM))
    for i, s in enumerate(PROXY_SOURCES, 1):
        print(f"  {c(f'[{i:>2}]', C.GREEN)} {s['name']:<34} {c(s['type'].upper(), C.MAGENTA)}")
    print()
    print(f"  {c('[A]', C.YELLOW)} Fetch from ALL sources")
    print(f"  {c('[0]', C.RED)} Back")
    print()

    choice = input(c("  [»] Select source(s), comma-separated (e.g. 1,3,5 or A): ", C.YELLOW)).strip().upper()

    if choice == "0":
        return
    elif choice == "A":
        sources_to_fetch = PROXY_SOURCES
    else:
        selected = []
        for token in choice.split(","):
            token = token.strip()
            try:
                idx = int(token) - 1
                if 0 <= idx < len(PROXY_SOURCES):
                    selected.append(PROXY_SOURCES[idx])
                else:
                    print(c(f"  [!] Index {token} out of range, skipping.", C.YELLOW))
            except ValueError:
                print(c(f"  [!] Invalid: {token}", C.YELLOW))
        if not selected:
            print(c("  [✘] No valid sources selected.", C.RED))
            return
        sources_to_fetch = selected

    fetched = []
    print()
    print(c("  Fetching...\n", C.DIM))

    for src in sources_to_fetch:
        print(c(f"  [↓] {src['name']:<40}", C.YELLOW), end=" ", flush=True)
        try:
            r = requests.get(src["url"], timeout=15,
                             headers={"User-Agent": random_ua()})
            if r.status_code == 200:
                lines = [l.strip() for l in r.text.split("\n")
                         if l.strip() and ":" in l and not l.strip().startswith("#")]
                valid = []
                for line in lines:
                    # strip metadata annotations (e.g. "1.2.3.4:80 US")
                    line = line.split()[0]
                    p = parse_proxy(f"{src['type']}://{line}")
                    if p:
                        valid.append(p)
                fetched.extend(valid)
                print(c(f"{len(valid)} proxies", C.GREEN))
            else:
                print(c(f"HTTP {r.status_code}", C.RED))
        except requests.exceptions.Timeout:
            print(c("Timeout", C.YELLOW))
        except Exception as e:
            print(c(f"Failed — {str(e)[:40]}", C.RED))

    # Deduplicate by host:port
    seen, unique = set(), []
    for p in fetched:
        key = f"{p['host']}:{p['port']}"
        if key not in seen:
            seen.add(key)
            unique.append(p)

    print()
    print(c(f"  [✔] {len(unique)} unique proxies fetched (deduped from {len(fetched)})", C.GREEN + C.BOLD))

    if not unique:
        print(c("  [✘] No proxies retrieved.", C.RED))
        return

    # Limit
    if len(unique) > FETCH_LIMIT:
        limit_choice = input(c(f"\n  [?] Limit to first {FETCH_LIMIT}? (Y/N, default Y): ", C.YELLOW)).strip().upper()
        if limit_choice != "N":
            unique = unique[:FETCH_LIMIT]
            print(c(f"  [i] Limited to {FETCH_LIMIT} proxies.", C.DIM))

    # Save raw list?
    save_raw = input(c("\n  [?] Save raw list before checking? (Y/N): ", C.YELLOW)).strip().upper()
    if save_raw == "Y":
        directory = resolve_output_dir(prompt=True)
        raw_path  = output_path(directory, f"oproxy_raw_{get_stamp()}.txt")
        try:
            with open(raw_path, "w") as f:
                for p in unique:
                    f.write(f"{p['type']}://{p['host']}:{p['port']}\n")
            print(c(f"  [✔] Raw list saved: {raw_path}", C.GREEN))
        except Exception as e:
            print(c(f"  [✘] Save failed: {e}", C.RED))

    # Check now?
    check_now = input(c("\n  [?] Check proxies now? (Y/N): ", C.YELLOW)).strip().upper()
    if check_now != "Y":
        print(c("  [i] Proxies fetched but not checked.", C.DIM))
        return

    try:
        tn_inp = input(c(f"\n  [»] Threads (1–{MAX_THREADS}, default {session_config['threads']}): ", C.YELLOW)).strip()
        threads_n = int(tn_inp) if tn_inp else session_config["threads"]
        threads_n = max(1, min(MAX_THREADS, threads_n))
    except ValueError:
        threads_n = session_config["threads"]

    detect = input(c("  [»] Detect anonymity? (Y/N, default N for speed): ", C.YELLOW)).strip().upper()
    detect_anon = detect == "Y"

    gs.bulk_results = []
    gs.live_stats   = {"alive": 0, "dead": 0, "timeout": 0, "total": 0}

    if not gs.MY_IP:
        print(c("\n  [*] Detecting your real IP...", C.DIM))
        gs.MY_IP = get_my_ip()

    print()
    print(c("  [CTRL+C to stop early and save results]\n", C.YELLOW))
    print_result_row({"host":"","port":"","status":"","type":"","anonymity":"",
                      "latency_ms":None,"country_code":"","speed_label":""},
                     show_header=True)

    gs.checking = True
    pbar  = ProgressBar(len(unique))
    start = time.time()

    def worker(proxy_info):
        if gs._interrupt_flag:
            return
        result = check_proxy(proxy_info, real_ip=gs.MY_IP, detect_anon=detect_anon,
                              timeout=session_config["timeout"])
        if result is None:
            return
        with check_lock:
            gs.bulk_results.append(result)
            s = result["status"]
            gs.live_stats["total"] += 1
            if s == "ALIVE":     gs.live_stats["alive"]   += 1
            elif s == "TIMEOUT": gs.live_stats["timeout"] += 1
            else:                gs.live_stats["dead"]    += 1
        print_result_row(result)
        pbar.update(1)

    try:
        with ThreadPoolExecutor(max_workers=threads_n) as executor:
            futures = {executor.submit(worker, p): p for p in unique}
            for future in as_completed(futures):
                if gs._interrupt_flag:
                    break
    except KeyboardInterrupt:
        gs._interrupt_flag = True
        print(c("\n\n  [!] Interrupted — saving partial results...", C.YELLOW))

    gs.checking = False
    pbar.done()
    elapsed = round(time.time() - start, 2)
    alive   = [r for r in gs.bulk_results if r["status"] == "ALIVE"]

    print()
    print(c(f"  [✔] {len(alive)} alive / {len(gs.bulk_results)} checked in {elapsed}s", C.GREEN + C.BOLD))
    ask_export(gs.bulk_results, "oproxy_fetched")
