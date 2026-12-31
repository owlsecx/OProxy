from __future__ import annotations

import os
import threading

from .constants_config import DEFAULT_THREADS, DEFAULT_TIMEOUT, MAX_RETRIES

# ═══════════════════════════════════════════════════════════════
# GLOBAL STATE
# ═══════════════════════════════════════════════════════════════


MY_IP          = None
check_lock     = threading.Lock()
print_lock     = threading.Lock()
bulk_results   = []
live_stats     = {"alive": 0, "dead": 0, "timeout": 0, "total": 0}
_interrupt_flag = False
checking        = False    # a bulk check runs: Ctrl+C stops it and keeps the results
write_failed    = False
session_config  = {
    "output_dir": os.getcwd(),
    "timeout":    DEFAULT_TIMEOUT,
    "threads":    DEFAULT_THREADS,
    "retries":    MAX_RETRIES,
    "detect_anon": True,
    "auto_geo":   True,
    "verbose":    False,
}
