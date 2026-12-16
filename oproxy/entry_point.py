# ════════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ════════════════════════════════════════════════════════════════════════════════
import signal
import sys

from .colour_design_system import C, c
from .constants_config import PROXY_SOURCES, VERSION
from .config_manager import ConfigManager
from .signal_handler import handle_interrupt
from .cli_args import apply_args, cli_mode, parse_args
from .main_menu import main_menu


def main():
    signal.signal(signal.SIGINT, handle_interrupt)

    args = parse_args()
    apply_args(args)

    cfg = ConfigManager()
    cfg.load()

    if getattr(args, "sources", False):
        print(f"OProxy v{VERSION} — {len(PROXY_SOURCES)} built-in proxy sources:")
        for src in PROXY_SOURCES:
            print(f"  [{src['type']:<6}]  {src['name']}")
        sys.exit(0)

    # CLI mode (non-interactive)
    if any([args.check, args.bulk, args.fetch]):
        cli_mode(args)

    # Interactive mode
    try:
        main_menu()
    except KeyboardInterrupt:
        print(c("\n\n  [!] Interrupted. Goodbye.\n", C.YELLOW))
        sys.exit(0)
    except Exception as e:
        print(c(f"\n  [FATAL] Unexpected error: {e}", C.RED + C.BOLD))
        sys.exit(1)
