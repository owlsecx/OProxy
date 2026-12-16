from __future__ import annotations

from collections import Counter

from .colour_design_system import C, c
from .constants_config import SPEED_LABELS
from .utilities import anon_color, get_flag, print_header, speed_color
from . import global_state as gs

# ═══════════════════════════════════════════════════════════════
# MODULE 5 — STATISTICS DASHBOARD
# ═══════════════════════════════════════════════════════════════


def module_stats():
    print_header("SESSION STATISTICS DASHBOARD")

    if not gs.bulk_results:
        print(c("  [!] No check results in this session yet.", C.YELLOW))
        print(c("  [i] Run a Single or Bulk check first.", C.DIM))
        return

    alive   = [r for r in gs.bulk_results if r["status"] == "ALIVE"]
    dead    = [r for r in gs.bulk_results if r["status"] == "DEAD"]
    timeout = [r for r in gs.bulk_results if r["status"] == "TIMEOUT"]
    latencies = [r["latency_ms"] for r in alive if r.get("latency_ms")]

    print(c(f"\n  Total Checked : {len(gs.bulk_results)}", C.WHITE))
    print(c(f"  Alive         : {len(alive)}", C.GREEN + C.BOLD))
    print(c(f"  Dead          : {len(dead)}", C.RED))
    print(c(f"  Timeout       : {len(timeout)}", C.YELLOW))
    if latencies:
        print(c(f"  Avg Latency   : {round(sum(latencies)/len(latencies))}ms", C.WHITE))
        print(c(f"  Min Latency   : {min(latencies)}ms", C.LIME))
        print(c(f"  Max Latency   : {max(latencies)}ms", C.RED))
    print()

    # Type breakdown
    type_c = Counter(r.get("type","?") for r in alive)
    if type_c:
        print(c("  ── Proxy Types (Alive) ──────────────────────────────────", C.DIM))
        for pt, cnt in type_c.most_common():
            bar_w = int(cnt / max(type_c.most_common(1)[0][1],1) * 30)
            bar   = c("█"*bar_w, C.MAGENTA) + c("░"*(30-bar_w), C.DIM)
            pt_s = c(f"{pt.upper():<10}", C.MAGENTA)
            print(f"  {pt_s} {bar} {c(str(cnt), C.WHITE)}")
        print()

    # Anonymity breakdown
    anon_c = Counter(r.get("anonymity","unknown") for r in alive)
    if anon_c:
        print(c("  ── Anonymity Levels (Alive) ─────────────────────────────", C.DIM))
        for an, cnt in anon_c.most_common():
            bar_w = int(cnt / max(anon_c.most_common(1)[0][1],1) * 30)
            bar   = c("█"*bar_w, anon_color(an)) + c("░"*(30-bar_w), C.DIM)
            an_s = c(f"{an.title():<14}", anon_color(an))
            print(f"  {an_s} {bar} {c(str(cnt), C.WHITE)}")
        print()

    # Speed breakdown
    speed_c = Counter(r.get("speed_label","?") for r in alive)
    if speed_c:
        print(c("  ── Speed Distribution (Alive) ───────────────────────────", C.DIM))
        for sp, cnt in speed_c.most_common():
            lat_approx = SPEED_LABELS.get(sp, (0,0))[0]
            bar_w = int(cnt / max(speed_c.most_common(1)[0][1],1) * 30)
            bar   = c("█"*bar_w, speed_color(lat_approx)) + c("░"*(30-bar_w), C.DIM)
            sp_s = c(f"{sp.title():<12}", speed_color(lat_approx))
            print(f"  {sp_s} {bar} {c(str(cnt), C.WHITE)}")
        print()

    # Top countries
    cc_c = Counter(r.get("country","Unknown") for r in alive if r.get("country"))
    if cc_c:
        print(c("  ── Top 10 Countries (Alive) ─────────────────────────────", C.DIM))
        for country, cnt in cc_c.most_common(10):
            cc    = next((r.get("country_code","") for r in alive if r.get("country")==country), "")
            flag  = get_flag(cc)
            bar_w = int(cnt / max(cc_c.most_common(1)[0][1],1) * 25)
            bar   = c("█"*bar_w, C.CYAN) + c("░"*(25-bar_w), C.DIM)
            print(f"  {flag} {c(country[:16], C.WHITE):<18} {bar} {c(str(cnt), C.YELLOW)}")
        print()
