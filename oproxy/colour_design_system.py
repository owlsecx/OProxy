from __future__ import annotations

# ═══════════════════════════════════════════════════════════════
# COLOR SYSTEM
# ═══════════════════════════════════════════════════════════════


class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    DIM     = "\033[2m"
    ORANGE  = "\033[38;5;214m"
    TEAL    = "\033[38;5;51m"
    PINK    = "\033[38;5;213m"
    LIME    = "\033[38;5;118m"
    GOLD    = "\033[38;5;220m"
    UNDER   = "\033[4m"
    BLINK   = "\033[5m"
    BG_RED  = "\033[41m"
    BG_GRN  = "\033[42m"
    BG_BLU  = "\033[44m"
    BG_CYN  = "\033[46m"

    NO_COLOR = False

    @classmethod
    def disable(cls):
        cls.NO_COLOR = True
        for attr in ["RED","GREEN","YELLOW","CYAN","WHITE","BOLD","RESET","MAGENTA",
                     "BLUE","DIM","ORANGE","TEAL","PINK","LIME","GOLD","UNDER",
                     "BLINK","BG_RED","BG_GRN","BG_BLU","BG_CYN"]:
            setattr(cls, attr, "")

def c(text, *clrs):
    if C.NO_COLOR:
        return str(text)
    return "".join(clrs) + str(text) + C.RESET

def cprint(text, *clrs):
    print(c(text, *clrs))
