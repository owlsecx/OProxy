from __future__ import annotations

from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# SIGNAL HANDLER
# ═══════════════════════════════════════════════════════════════


def handle_interrupt(sig, frame):
    gs._interrupt_flag = True
