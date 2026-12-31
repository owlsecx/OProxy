from __future__ import annotations

from .colour_design_system import C, c
from .compare import compare_results, load_results, print_changes
from .export_engine import export_html
from .utilities import print_header, resolve_output_dir

# ═══════════════════════════════════════════════════════════════
# MODULE 7 — COMPARE TWO RESULT FILES
# ═══════════════════════════════════════════════════════════════


def module_compare():
    print_header("COMPARE RESULTS", "Two saved JSON files — died, new, slower, other exit")
    old = input(c("  [»] Older JSON file: ", C.CYAN)).strip()
    new = input(c("  [»] Newer JSON file: ", C.CYAN)).strip() if old else ""
    if not new:
        return
    try:
        first, second = load_results(old), load_results(new)
    except (OSError, ValueError) as e:
        print(c(f"  [✘] {e}", C.RED))
        return
    print()
    changes = compare_results(first, second)
    print_changes(changes)
    if input(c("\n  [»] Save as page? (y/N): ", C.YELLOW)).strip().lower() == "y":
        export_html(second, resolve_output_dir(prompt=True), "oproxy_compare", changes)
