from __future__ import annotations

import signal
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# SIGNAL HANDLER
# ═══════════════════════════════════════════════════════════════


def handle_interrupt(sig, frame):
    if gs.checking:
        gs._interrupt_flag = True
        return
    signal.signal(signal.SIGINT, signal.SIG_IGN)    # a packaged program gets it twice
    raise KeyboardInterrupt
