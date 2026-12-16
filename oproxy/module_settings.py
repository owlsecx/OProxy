from __future__ import annotations

from pathlib import Path

from .colour_design_system import C, c
from .config_manager import ConfigManager
from .constants_config import CONFIG_FILE, MAX_THREADS
from .global_state import session_config
from .utilities import print_header

# ═══════════════════════════════════════════════════════════════
# MODULE 6 — SETTINGS
# ═══════════════════════════════════════════════════════════════


def module_settings():
    cfg_mgr = ConfigManager()
    while True:
        print_header("SETTINGS & CONFIGURATION")
        print(c(f"  Current Configuration:", C.CYAN + C.BOLD))
        print()
        settings_rows = [
            ("1", "Default Threads",      str(session_config["threads"]),     "Concurrent workers"),
            ("2", "Default Timeout",      f"{session_config['timeout']}s",    "Per-proxy timeout"),
            ("3", "Retry Count",          str(session_config["retries"]),     "Retries on failure"),
            ("4", "Output Directory",     session_config["output_dir"],        "Default save path"),
            ("5", "Anonymity Detection",  "Enabled" if session_config["detect_anon"] else "Disabled", ""),
            ("6", "GeoIP Lookup",         "Enabled" if session_config["auto_geo"] else "Disabled",    ""),
            ("7", "No-Color Mode",        "Off" if not C.NO_COLOR else "On",  ""),
        ]
        for num, name, val, hint in settings_rows:
            val_clr = C.GREEN if val in ("Enabled","Off") else C.RED if val in ("Disabled","On") else C.CYAN
            h = c(f"  ({hint})", C.DIM) if hint else ""
            print(f"  {c(f'[{num}]', C.GREEN)}  {c(name+':'  , C.WHITE):<28} {c(val, val_clr)}{h}")

        print()
        print(f"  {c('[R]', C.YELLOW)}  Reset to defaults")
        print(f"  {c('[S]', C.YELLOW)}  Save config to {CONFIG_FILE}")
        print(f"  {c('[0]', C.RED)}  Back")
        print()

        choice = input(c("  [»] Setting to change: ", C.YELLOW)).strip().upper()

        if choice == "0":
            return
        elif choice == "1":
            try:
                v = int(input(c(f"  Threads (1–{MAX_THREADS}): ", C.CYAN)).strip())
                session_config["threads"] = max(1, min(MAX_THREADS, v))
                print(c(f"  [✔] Threads set to {session_config['threads']}", C.GREEN))
            except ValueError:
                print(c("  [✘] Invalid.", C.RED))
        elif choice == "2":
            try:
                v = int(input(c("  Timeout seconds (3–60): ", C.CYAN)).strip())
                session_config["timeout"] = max(3, min(60, v))
                print(c(f"  [✔] Timeout set to {session_config['timeout']}s", C.GREEN))
            except ValueError:
                print(c("  [✘] Invalid.", C.RED))
        elif choice == "3":
            try:
                v = int(input(c("  Retries (0–5): ", C.CYAN)).strip())
                session_config["retries"] = max(0, min(5, v))
                print(c(f"  [✔] Retries set to {session_config['retries']}", C.GREEN))
            except ValueError:
                print(c("  [✘] Invalid.", C.RED))
        elif choice == "4":
            path = input(c("  Output directory path: ", C.CYAN)).strip()
            if path:
                try:
                    Path(path).mkdir(parents=True, exist_ok=True)
                    session_config["output_dir"] = path
                    print(c(f"  [✔] Output dir set: {path}", C.GREEN))
                except Exception as e:
                    print(c(f"  [✘] Error: {e}", C.RED))
        elif choice == "5":
            session_config["detect_anon"] = not session_config["detect_anon"]
            state = "Enabled" if session_config["detect_anon"] else "Disabled"
            print(c(f"  [✔] Anonymity detection: {state}", C.GREEN))
        elif choice == "6":
            session_config["auto_geo"] = not session_config["auto_geo"]
            state = "Enabled" if session_config["auto_geo"] else "Disabled"
            print(c(f"  [✔] GeoIP lookup: {state}", C.GREEN))
        elif choice == "7":
            if C.NO_COLOR:
                print(c("  [!] Restart without --no-color to re-enable colors.", C.YELLOW))
            else:
                C.disable()
                print("  [✔] Colors disabled for this session.")
        elif choice == "R":
            cfg_mgr.reset()
            print(c("  [✔] Settings reset to defaults.", C.GREEN))
        elif choice == "S":
            cfg_mgr.save()
            print(c(f"  [✔] Config saved to {CONFIG_FILE}", C.GREEN))
