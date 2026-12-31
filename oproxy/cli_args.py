from __future__ import annotations

from .compare import print_changes
from .compare import compare_results
from .compare import load_results
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import os
import sys

from .colour_design_system import C
from .constants_config import AUTHOR, DEFAULT_THREADS, DEFAULT_TIMEOUT, MAX_THREADS, PROXY_SOURCES, TEST_URLS, VERSION, WEBSITE
from .core_checker import check_proxy
from .deps import requests
from .export_engine import export_html, export_json, export_txt
from .global_state import check_lock, session_config
from .proxy_parser import parse_proxy
from .utilities import get_my_ip, get_stamp, output_path, random_ua
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# CLI ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════


def parse_args():
    parser = argparse.ArgumentParser(
        prog="OProxy",
        description=f"OProxy v{VERSION} — Professional Proxy Intelligence Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"  Author: {AUTHOR} | {WEBSITE}"
    )
    parser.add_argument("--check",    metavar="PROXY",  help="Check a single proxy")
    parser.add_argument("--bulk",     metavar="FILE",   help="Bulk check from file")
    parser.add_argument("--baseline", metavar="OLD.json", help="with --bulk: show what changed since these results")
    parser.add_argument("--compare",  nargs=2, metavar=("OLD.json", "NEW.json"), help="Compare two saved result files")
    parser.add_argument("--html",     action="store_true", help="with --bulk or --compare: write an HTML report, too")
    parser.add_argument("--fetch",    action="store_true", help="Fetch from all sources")
    parser.add_argument("--threads",  type=int,         help=f"Threads (default: {DEFAULT_THREADS})")
    parser.add_argument("--timeout",  type=int,         help=f"Timeout seconds (default: {DEFAULT_TIMEOUT})")
    parser.add_argument("--output",   metavar="DIR",    help="Output directory")
    parser.add_argument("--no-color", action="store_true", help="Disable colored output")
    parser.add_argument("--no-anon",  action="store_true", help="Skip anonymity detection")
    parser.add_argument("--no-geo",   action="store_true", help="Skip GeoIP lookup")
    parser.add_argument("--sources",  action="store_true", help="List built-in proxy sources and exit")
    parser.add_argument("--test-url", metavar="URL", help="Prepend a custom liveness test URL")
    parser.add_argument("--version",  action="version", version=f"OProxy v{VERSION}")
    return parser.parse_args()


def apply_args(args):
    if args.no_color:
        C.disable()
    if args.threads:
        session_config["threads"] = max(1, min(MAX_THREADS, args.threads))
    if args.timeout:
        session_config["timeout"] = max(1, args.timeout)
    if args.output:
        session_config["output_dir"] = args.output
        Path(args.output).mkdir(parents=True, exist_ok=True)
    if args.no_anon:
        session_config["detect_anon"] = False
    if args.no_geo:
        session_config["auto_geo"] = False
    if getattr(args, "test_url", None):
        TEST_URLS[:] = [args.test_url] + TEST_URLS


def cli_mode(args):
    """Non-interactive CLI mode."""
    if args.compare:
        try:
            old, new = (load_results(p) for p in args.compare)
        except (OSError, ValueError) as e:
            print(f"[ERROR] {e}")
            sys.exit(1)
        changes = compare_results(old, new)
        print_changes(changes)
        if args.html:
            export_html(new, session_config["output_dir"], "oproxy_compare", changes)
        sys.exit(1 if gs.write_failed else 0)
    baseline = None
    if args.baseline:
        try:
            baseline = load_results(args.baseline)
        except (OSError, ValueError) as e:
            print(f"[ERROR] {e}")
            sys.exit(1)

    gs.MY_IP = get_my_ip()

    if args.check:
        proxy_info = parse_proxy(args.check)
        if not proxy_info:
            print(f"[ERROR] Invalid proxy format: {args.check}")
            sys.exit(1)
        result = check_proxy(proxy_info, real_ip=gs.MY_IP, detect_anon=session_config["detect_anon"])
        print(json.dumps(result, indent=2))
        if result and result["status"] == "ALIVE":
            sys.exit(0)
        sys.exit(1)

    if args.bulk:
        if not os.path.isfile(args.bulk):
            print(f"[ERROR] File not found: {args.bulk}")
            sys.exit(1)
        with open(args.bulk, "r", encoding="utf-8", errors="ignore") as f:
            lines = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        proxies = [p for p in [parse_proxy(l) for l in lines] if p]
        if not proxies:
            print(f"[ERROR] No valid proxy in {args.bulk}")
            sys.exit(1)
        print(f"[*] Loaded {len(proxies)} proxies | Threads: {session_config['threads']}")

        gs.bulk_results = []
        gs.live_stats   = {"alive": 0, "dead": 0, "timeout": 0, "total": 0}

        def worker(p):
            r = check_proxy(p, real_ip=gs.MY_IP, detect_anon=session_config["detect_anon"],
                            timeout=session_config["timeout"])
            if r:
                with check_lock:
                    gs.bulk_results.append(r)
                    gs.live_stats["total"] += 1
                    if r["status"] == "ALIVE": gs.live_stats["alive"] += 1
                    elif r["status"] == "TIMEOUT": gs.live_stats["timeout"] += 1
                    else: gs.live_stats["dead"] += 1
                print(f"[{r['status']:<7}] {r['host']}:{r['port']} | {'—' if r.get('latency_ms') is None else str(r['latency_ms']) + 'ms'} | {r.get('country_code') or '?'}")

        with ThreadPoolExecutor(max_workers=session_config["threads"]) as ex:
            gs.checking = True
            list(ex.map(worker, proxies))
        gs.checking = False
        if gs._interrupt_flag:
            print("[!] Interrupted — saving partial results")

        directory = session_config["output_dir"]
        export_json(gs.bulk_results, directory, "oproxy_cli_bulk")
        export_txt(gs.bulk_results, directory, "oproxy_cli_bulk_working")
        changes = None
        if baseline is not None:
            changes = compare_results(baseline, gs.bulk_results)
            print("\nChanges since the earlier results")
            print_changes(changes)
        if args.html:
            export_html(gs.bulk_results, directory, "oproxy_cli_bulk", changes)
        print(f"\n[✔] {gs.live_stats['alive']} alive / {gs.live_stats['total']} checked")
        sys.exit(1 if gs.write_failed else 0)

    if args.fetch:
        print(f"[*] Fetching from all {len(PROXY_SOURCES)} sources...")
        fetched = []
        for src in PROXY_SOURCES:
            try:
                r = requests.get(src["url"], timeout=15, headers={"User-Agent": random_ua()})
                if r.status_code == 200:
                    lines = [l.strip().split()[0] for l in r.text.split("\n")
                             if l.strip() and ":" in l and not l.startswith("#")]
                    valid = [p for p in [parse_proxy(f"{src['type']}://{l}") for l in lines] if p]
                    fetched.extend(valid)
                    print(f"  [✔] {src['name']}: {len(valid)}")
            except Exception as e:
                print(f"  [✘] {src['name']}: {e}")

        seen, unique = set(), []
        for p in fetched:
            key = f"{p['host']}:{p['port']}"
            if key not in seen:
                seen.add(key)
                unique.append(p)

        directory = session_config["output_dir"]
        path = output_path(directory, f"oproxy_fetched_{get_stamp()}.txt")
        with open(path, "w") as f:
            for p in unique:
                f.write(f"{p['type']}://{p['host']}:{p['port']}\n")
        print(f"\n[✔] {len(unique)} unique proxies saved to {path}")
        sys.exit(0)
