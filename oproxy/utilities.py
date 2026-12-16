from __future__ import annotations

from datetime import datetime
from pathlib import Path
import os
import random
import re

from .colour_design_system import C, c
from .constants_config import COUNTRY_FLAGS, SPEED_LABELS, USER_AGENTS
from .deps import HTTPAdapter, Retry, requests
from .global_state import session_config

# ═══════════════════════════════════════════════════════════════
# UTILITIES
# ═══════════════════════════════════════════════════════════════


def clear():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    try:
        input(c("\n  [↩] Press Enter to return to main menu...", C.DIM))
    except (KeyboardInterrupt, EOFError):
        pass

def print_header(title, subtitle=""):
    W = 70
    print()
    print(c("  ╔" + "═" * W + "╗", C.CYAN))
    t_pad  = (W - len(title)) // 2
    t_line = " " * t_pad + c(title, C.BOLD + C.WHITE) + " " * (W - len(title) - t_pad)
    print(c("  ║", C.CYAN) + t_line + c("║", C.CYAN))
    if subtitle:
        s_pad  = (W - len(subtitle)) // 2
        s_line = " " * s_pad + c(subtitle, C.DIM) + " " * (W - len(subtitle) - s_pad)
        print(c("  ║", C.CYAN) + s_line + c("║", C.CYAN))
    print(c("  ╚" + "═" * W + "╝", C.CYAN))
    print()

def get_stamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def get_my_ip():
    for url in ["https://api.ipify.org", "https://checkip.amazonaws.com", "https://icanhazip.com"]:
        try:
            r = requests.get(url, timeout=5)
            ip = r.text.strip()
            if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", ip):
                return ip
        except Exception:
            continue
    return "Unknown"

def get_speed_label(ms):
    if ms is None:
        return "—"
    for label, (lo, hi) in SPEED_LABELS.items():
        if lo <= ms < hi:
            return label
    return "crawling"

def speed_color(ms):
    if ms is None:
        return C.DIM
    if ms < 300:
        return C.LIME
    if ms < 800:
        return C.GREEN
    if ms < 2000:
        return C.YELLOW
    if ms < 5000:
        return C.ORANGE
    return C.RED

def anon_color(anon):
    return {
        "elite":       C.LIME,
        "anonymous":   C.YELLOW,
        "transparent": C.RED,
    }.get(anon, C.DIM)

def get_flag(cc):
    return COUNTRY_FLAGS.get(cc.upper(), "🌐") if cc else "🌐"

def random_ua():
    return random.choice(USER_AGENTS)

def make_session(retries=2):
    s   = requests.Session()
    ret = Retry(total=retries, backoff_factor=0.3,
                status_forcelist=[500, 502, 503, 504],
                allowed_methods=["GET"])
    adp = HTTPAdapter(max_retries=ret)
    s.mount("http://",  adp)
    s.mount("https://", adp)
    s.headers.update({"User-Agent": random_ua()})
    return s

def resolve_output_dir(prompt=True):
    """Ask user to choose or confirm output directory."""
    current = session_config["output_dir"]
    if not prompt:
        Path(current).mkdir(parents=True, exist_ok=True)
        return current

    print()
    print(c("  ┌─ Output Location ─────────────────────────────────────────────────", C.CYAN))
    print(c(f"  │  Current default: ", C.DIM) + c(current, C.CYAN))
    print(c("  │", C.DIM))
    print(c("  │  [1] Use current default", C.WHITE))
    print(c("  │  [2] Enter a custom path for this session", C.WHITE))
    print(c("  │  [3] Use current working directory", C.WHITE))
    print(c("  └────────────────────────────────────────────────────────────────────", C.CYAN))
    print()
    choice = input(c("  [»] Choose output location [1/2/3]: ", C.YELLOW)).strip()

    if choice == "2":
        path = input(c("  [»] Enter output path: ", C.CYAN)).strip()
        if not path:
            path = current
        try:
            Path(path).mkdir(parents=True, exist_ok=True)
            print(c(f"  [✔] Output directory set: {path}", C.GREEN))
            return path
        except Exception as e:
            print(c(f"  [!] Could not create path ({e}), using default.", C.YELLOW))
            return current
    elif choice == "3":
        cwd = os.getcwd()
        print(c(f"  [✔] Using CWD: {cwd}", C.GREEN))
        return cwd
    else:
        print(c(f"  [✔] Using: {current}", C.DIM))
        return current

def output_path(directory, filename):
    Path(directory).mkdir(parents=True, exist_ok=True)
    return os.path.join(directory, filename)
