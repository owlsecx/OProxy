from __future__ import annotations

import re

from .colour_design_system import C, c
from .constants_config import AUTHOR, PROXY_SOURCES, VERSION, WEBSITE
from .global_state import session_config
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# BANNER & HELP
# ═══════════════════════════════════════════════════════════════


def banner():
    print()
    art = r"""
   ██████╗ ██████╗ ██████╗  ██████╗ ██╗  ██╗██╗   ██╗
  ██╔═══██╗██╔══██╗██╔══██╗██╔═══██╗╚██╗██╔╝╚██╗ ██╔╝
  ██║   ██║██████╔╝██████╔╝██║   ██║ ╚███╔╝  ╚████╔╝
  ██║   ██║██╔═══╝ ██╔══██╗██║   ██║ ██╔██╗   ╚██╔╝
  ╚██████╔╝██║     ██║  ██║╚██████╔╝██╔╝ ██╗   ██║
   ╚═════╝ ╚═╝     ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝   ╚═╝"""
    for line in art.split("\n"):
        print(c(line, C.CYAN))
    print()
    tag_line = f"  {c('Professional Proxy Intelligence Framework', C.BOLD + C.MAGENTA)}  {c(f'v{VERSION}', C.GOLD)}"
    print(tag_line)
    print(c("  ─────────────────────────────────────────────────────────────────", C.DIM))
    caps = "  Single · Bulk · Fetch · Anonymity · GeoIP · Filter · Export · Stats"
    print(c(caps, C.DIM + C.WHITE))
    print(c("  ─────────────────────────────────────────────────────────────────", C.DIM))
    print(f"  {c('Author:', C.DIM)} {c(AUTHOR, C.CYAN)}   {c('Web:', C.DIM)} {c(WEBSITE, C.CYAN)}")
    if gs.MY_IP:
        print(f"  {c('Your IP:', C.DIM)} {c(gs.MY_IP, C.YELLOW)}")
    print(c("  ─────────────────────────────────────────────────────────────────", C.DIM))
    print()


def show_help():
    W = 74
    def box_top(title=""):
        inner = f"  {c('❖', C.GOLD)}  {c(title, C.BOLD + C.WHITE)}  {c('❖', C.GOLD)}"
        pad   = W - len(title) - 8
        print(c("╔" + "═" * W + "╗", C.CYAN))
        print(c("║", C.CYAN) + " " * ((W - len(title) - 6) // 2) + inner + " " * ((W - len(title) - 6 + 1) // 2) + c("║", C.CYAN))
        print(c("╠" + "═" * W + "╣", C.CYAN))

    def box_section(title):
        left   = f"  ╔═╡ {title} ╞"
        right  = "═" * (W - len(left) + 4)
        print()
        print(c("║", C.CYAN) + c(f"  ╔═╡ ", C.DIM + C.CYAN) + c(title, C.YELLOW + C.BOLD) + c(f" ╞{'═'*(W - len(left) + 4 - 2)}", C.DIM + C.CYAN) + c("║", C.CYAN))

    def box_row(text, pad_char=" "):
        padded = f"  │  {text}"
        pad    = W - len(re.sub(r'\033\[[0-9;]*m', '', padded))
        print(c("║", C.CYAN) + padded + " " * max(pad, 0) + c("║", C.CYAN))

    def box_blank():
        print(c("║", C.CYAN) + " " * W + c("║", C.CYAN))

    def box_sep():
        print(c("╠" + "─" * W + "╣", C.DIM + C.CYAN))

    def box_bottom():
        print(c("╚" + "═" * W + "╝", C.CYAN))

    print()
    box_top("OProxy — Help & Usage Guide")

    # Description
    box_section("DESCRIPTION")
    box_blank()
    box_row(c("OProxy is a Professional Proxy Intelligence Framework built for", C.WHITE))
    box_row(c("Debian-based systems. It checks, fetches, filters, and exports", C.WHITE))
    box_row(c("proxy data with full anonymity detection and GeoIP support.", C.WHITE))
    box_blank()

    # Menu options
    box_section("MAIN MENU OPTIONS")
    box_blank()
    opts = [
        ("[1] Check Single Proxy", "Test one proxy with full detail report"),
        ("[2] Bulk Check",         "Thread-powered check of a proxy list file"),
        ("[3] Fetch Free Proxies", f"Pull from {len(PROXY_SOURCES)} live online sources"),
        ("[4] Filter & Sort",      "Advanced filter on saved JSON results"),
        ("[5] Statistics",         "View session stats and top countries"),
        ("[6] Settings",           "Configure threads, timeout, output dir"),
        ("[7] Compare Results",    "What changed between two JSON files"),
        ("[H] Help",               "This help screen"),
        ("[0] Exit",               "Quit OProxy gracefully"),
    ]
    for opt, desc in opts:
        row = c(f"  {opt:<28}", C.GREEN) + c(desc, C.WHITE)
        box_row(row)
    box_blank()

    # Proxy formats
    box_section("ACCEPTED PROXY FORMATS")
    box_blank()
    fmts = [
        ("host:port",                "192.168.1.1:8080"),
        ("type://host:port",         "socks5://1.2.3.4:1080"),
        ("type://user:pass@host:port","socks5://admin:secret@1.2.3.4:1080"),
        ("host:port:user:pass",      "1.2.3.4:8080:admin:secret"),
    ]
    for fmt, ex in fmts:
        row = c(f"  {fmt:<32}", C.TEAL) + c(f"← {ex}", C.DIM)
        box_row(row)
    box_blank()

    # Anonymity levels
    box_section("ANONYMITY LEVELS")
    box_blank()
    anons = [
        ("🔴 Transparent", "Exposes your real IP — dangerous, avoid using"),
        ("🟡 Anonymous",   "Hides your IP but reveals proxy-related headers"),
        ("🟢 Elite",       "Fully hides your IP and all proxy indicators"),
    ]
    for label, desc in anons:
        row = c(f"  {label:<18}", C.WHITE) + c(f"→ {desc}", C.DIM)
        box_row(row)
    box_blank()

    # Speed ratings
    box_section("SPEED RATINGS")
    box_blank()
    speeds = [
        ("⚡ Blazing",  "< 300ms",   "Excellent — real-time use"),
        ("🚀 Fast",     "< 800ms",   "Great — most tasks"),
        ("🚗 Moderate", "< 2000ms",  "Acceptable — general browsing"),
        ("🐢 Slow",     "< 5000ms",  "Poor — minimal use"),
        ("💀 Crawling", "> 5000ms",  "Unusable — skip it"),
    ]
    for label, rng, desc in speeds:
        row = c(f"  {label:<16}", C.WHITE) + c(f"{rng:<12}", C.YELLOW) + c(desc, C.DIM)
        box_row(row)
    box_blank()

    # Supported types
    box_section("SUPPORTED PROXY TYPES")
    box_blank()
    types = [
        ("HTTP",   "Standard web proxy — widely supported"),
        ("HTTPS",  "Encrypted tunnel proxy — secure web traffic"),
        ("SOCKS4", "Low-level TCP proxy — no auth support"),
        ("SOCKS5", "Advanced proxy — auth, UDP, IPv6 support"),
    ]
    for pt, desc in types:
        row = c(f"  {pt:<10}", C.MAGENTA + C.BOLD) + c(f"→ {desc}", C.WHITE)
        box_row(row)
    box_row(c("  Note: SOCKS support requires:  pip install PySocks", C.DIM))
    box_blank()

    # Export formats
    box_section("EXPORT / OUTPUT FORMATS")
    box_blank()
    exports = [
        ("[J] JSON",        "Full detail — all proxy data with metadata"),
        ("[T] TXT",         "Working proxies only — type://host:port format"),
        ("[C] CSV",         "Spreadsheet-compatible — all fields"),
        ("[H] HTML",        "Beautiful color-coded report — browser ready"),
        ("[X] XML",         "Structured data — for integration/parsing"),
        ("[L] Log",         "Session log appended to oproxy_log.txt"),
        ("[A] All",         "Export in all formats at once"),
        ("[N] Skip",        "Do not save results this time"),
    ]
    for fmt, desc in exports:
        row = c(f"  {fmt:<16}", C.GREEN) + c(f"→ {desc}", C.WHITE)
        box_row(row)
    box_blank()

    # Output directory
    box_section("OUTPUT DIRECTORY")
    box_blank()
    box_row(c("  Every export session asks for your preferred output location.", C.WHITE))
    box_row(c("  You can set a default via [6] Settings → Output Directory.", C.WHITE))
    box_row(c("  Current default: ", C.DIM) + c(session_config["output_dir"], C.CYAN))
    box_blank()

    # CLI args
    box_section("COMMAND LINE ARGUMENTS")
    box_blank()
    args_help = [
        ("--check <proxy>",      "Check a single proxy directly"),
        ("--bulk  <file>",       "Bulk check from file non-interactively"),
        ("--fetch",              "Fetch from all sources and save"),
        ("--threads <n>",        "Number of threads (default: 50)"),
        ("--timeout <s>",        "Timeout in seconds (default: 10)"),
        ("--output <dir>",       "Output directory path"),
        ("--no-color",           "Disable colored output (pipe-friendly)"),
        ("--no-anon",            "Skip anonymity detection (faster)"),
        ("--no-geo",             "Skip GeoIP lookup (faster)"),
        ("--version",            "Show version and exit"),
    ]
    for arg, desc in args_help:
        row = c(f"  {arg:<28}", C.LIME) + c(desc, C.DIM)
        box_row(row)
    box_blank()

    # Disclaimer
    box_section("DISCLAIMER")
    box_blank()
    box_row(c("  ⚠  Use OProxy responsibly and in compliance with local laws.", C.YELLOW))
    box_row(c("  ⚠  Free proxies may be slow, insecure, or honeypots.", C.YELLOW))
    box_row(c("  ⚠  Never route sensitive data through untrusted proxies.", C.YELLOW))
    box_blank()
    box_bottom()
    print()
