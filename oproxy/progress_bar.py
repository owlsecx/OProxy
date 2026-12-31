from __future__ import annotations

import sys
import threading
import time

from .colour_design_system import C, c
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# PROGRESS BAR
# ═══════════════════════════════════════════════════════════════


class ProgressBar:
    def __init__(self, total, width=50, label="Progress"):
        self.total   = max(total, 1)
        self.width   = width
        self.label   = label
        self.current = 0
        self.start   = time.time()
        self._lock   = threading.Lock()

    def update(self, n=1):
        with self._lock:
            self.current = min(self.current + n, self.total)
            self._draw()

    def set(self, n):
        with self._lock:
            self.current = min(n, self.total)
            self._draw()

    def _draw(self):
        pct     = self.current / self.total
        filled  = int(self.width * pct)
        bar     = c("█" * filled, C.CYAN) + c("░" * (self.width - filled), C.DIM)
        elapsed = time.time() - self.start
        eta     = (elapsed / pct - elapsed) if pct > 0 else 0
        stats   = f"{c(str(gs.live_stats['alive']), C.GREEN)}↑ {c(str(gs.live_stats['dead']), C.RED)}✘ {c(str(gs.live_stats['timeout']), C.YELLOW)}⏱"
        line    = f"\r  {bar} {c(f'{pct*100:5.1f}%', C.BOLD)} {c(f'{self.current}/{self.total}', C.WHITE)} [{stats}] ETA:{c(f'{eta:.0f}s', C.CYAN)}"
        sys.stdout.write(line)
        sys.stdout.flush()

    def done(self):
        sys.stdout.write("\n")
        sys.stdout.flush()
