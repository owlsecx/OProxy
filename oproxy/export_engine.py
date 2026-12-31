from __future__ import annotations

from . import global_state as gs
from .compare import CHANGE_LEVEL
from .htmlkit import html_chip, html_page, html_search, html_table, html_tiles
from datetime import datetime
import csv
import json

from .colour_design_system import C, c
from .constants_config import AUTHOR, TOOL_NAME, VERSION, WEBSITE
from .utilities import get_stamp, output_path, resolve_output_dir

# ═══════════════════════════════════════════════════════════════
# EXPORT ENGINE
# ═══════════════════════════════════════════════════════════════


def _safe_write(path, func):
    try:
        func(path)
        print(c(f"  [✔] Saved: {path}", C.GREEN))
    except Exception as e:
        gs.write_failed = True
        print(c(f"  [✘] Failed ({path}): {e}", C.RED))

def export_json(data, directory, prefix="oproxy"):
    path = output_path(directory, f"{prefix}_{get_stamp()}.json")
    _safe_write(path, lambda p: open(p, "w", encoding="utf-8").write(
        json.dumps({"generated": datetime.now().isoformat(),
                    "tool": TOOL_NAME, "version": VERSION,
                    "total": len(data),
                    "alive": sum(1 for x in data if x.get("status")=="ALIVE"),
                    "proxies": data}, indent=2, ensure_ascii=False)
    ))

def export_txt(data, directory, prefix="oproxy_working"):
    path = output_path(directory, f"{prefix}_{get_stamp()}.txt")
    working = [p for p in data if p.get("status") == "ALIVE"]
    def write(p):
        with open(p, "w", encoding="utf-8") as f:
            f.write(f"# OProxy v{VERSION} — Working Proxies — {datetime.now()}\n")
            f.write(f"# Total: {len(working)}\n\n")
            for px in working:
                f.write(f"{px.get('type','http')}://{px['host']}:{px['port']}\n")
    _safe_write(path, write)
    print(c(f"  [i] ({len(working)} working proxies)", C.DIM))

def export_csv(data, directory, prefix="oproxy"):
    path = output_path(directory, f"{prefix}_{get_stamp()}.csv")
    fields = ["host","port","type","status","latency_ms","speed_label","anonymity",
              "country","country_code","city","region","isp","org","proxy_ip",
              "timezone","checked_at","error"]
    def write(p):
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(data)
    _safe_write(path, write)

def export_html(data, directory, prefix="oproxy", changes=None):
    path = output_path(directory, f"{prefix}_{get_stamp()}.html")
    alive = [p for p in data if p.get("status") == "ALIVE"]
    times = sorted(p["latency_ms"] for p in alive if p.get("latency_ms") is not None)
    body = html_tiles([
        ("Checked", len(data), "proxies"), ("Alive", len(alive), f"{len(alive) / max(len(data), 1):.0%}"),
        ("Elite", sum(1 for p in alive if p.get("anonymity") == "elite"), "hide themselves"),
        ("Median time", f"{times[len(times) // 2]} ms" if times else "–", "of the alive ones"),
        ("Countries", len({p.get("country_code") for p in alive if p.get("country_code")}), "")])
    if changes is not None:
        body += "<h2>Changes since the earlier results</h2>" + html_table(
            ["Change", "Proxy", "Before", "Now"],
            [[(html_chip(c_["change"], CHANGE_LEVEL[c_["change"]]), "n"), c_["proxy"], c_["before"], c_["now"]] for c_ in changes]
        ) if changes else "<h2>No changes since the earlier results</h2>"
    level = {"ALIVE": "low", "TIMEOUT": "medium"}
    body += "<h2>Results</h2>" + html_search("Filter by address, country, type…") + html_table(
        ["Status", "Proxy", "Type", "Anonymity", "Time ms", "Exit address", "Country", "City", "ISP", "Checked", "Error"],
        [[(html_chip(p.get("status", "DEAD"), level.get(p.get("status"), "info")), "n"), f"{p['host']}:{p['port']}",
          p.get("type", "http").upper(), p.get("anonymity", "unknown"), "–" if p.get("latency_ms") is None else p["latency_ms"],
          p.get("proxy_ip") or "–", p.get("country") or "–", p.get("city") or "–", p.get("isp") or "–",
          p.get("checked_at", ""), p.get("error", "")] for p in data], True)
    page = html_page(TOOL_NAME, VERSION, f"{AUTHOR} · {WEBSITE}", "proxy check",
                     [("Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))], body)
    _safe_write(path, lambda p: open(p, "w", encoding="utf-8").write(page))

def export_xml(data, directory, prefix="oproxy"):
    path = output_path(directory, f"{prefix}_{get_stamp()}.xml")
    def write(p):
        with open(p, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write(f'<oproxy version="{VERSION}" generated="{datetime.now().isoformat()}">\n')
            for px in data:
                f.write("  <proxy>\n")
                for k, v in px.items():
                    safe = str(v).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
                    f.write(f"    <{k}>{safe}</{k}>\n")
                f.write("  </proxy>\n")
            f.write("</oproxy>\n")
    _safe_write(path, write)

def log_session(content, directory):
    path = output_path(directory, "oproxy_log.txt")
    stamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{stamp} — OProxy v{VERSION}\n")
            f.write(content + "\n")
            f.write("─" * 70 + "\n\n")
        print(c(f"  [✔] Appended to log: {path}", C.GREEN))
    except Exception as e:
        print(c(f"  [✘] Log failed: {e}", C.RED))


def ask_export(proxies, prefix="oproxy"):
    """
    Fully interactive export menu:
      1. User picks output directory
      2. User picks format(s)
    """
    if not proxies:
        print(c("  [!] No data to export.", C.YELLOW))
        return

    alive   = [p for p in proxies if p.get("status") == "ALIVE"]
    dead    = [p for p in proxies if p.get("status") == "DEAD"]
    timeout = [p for p in proxies if p.get("status") == "TIMEOUT"]

    print()
    print(c("  ╔═══════════════════════════════════════════════════════╗", C.CYAN))
    print(c("  ║", C.CYAN) + c("               EXPORT RESULTS                          ", C.BOLD + C.WHITE) + c("║", C.CYAN))
    print(c("  ╠═══════════════════════════════════════════════════════╣", C.CYAN))
    print(c("  ║", C.CYAN) + c(f"   Total: {len(proxies)}  |  Alive: {len(alive)}  |  Dead: {len(dead)}  |  Timeout: {len(timeout)}", C.WHITE) + " " * max(0, 55 - len(f"   Total: {len(proxies)}  |  Alive: {len(alive)}  |  Dead: {len(dead)}  |  Timeout: {len(timeout)}")) + c("║", C.CYAN))
    print(c("  ╠═══════════════════════════════════════════════════════╣", C.CYAN))
    print(c("  ║", C.CYAN) + c("   [J] JSON    — Full data with metadata               ", C.WHITE) + c("║", C.CYAN))
    print(c("  ║", C.CYAN) + c("   [T] TXT     — Working proxies only (type://h:p)     ", C.WHITE) + c("║", C.CYAN))
    print(c("  ║", C.CYAN) + c("   [C] CSV     — Spreadsheet-compatible                ", C.WHITE) + c("║", C.CYAN))
    print(c("  ║", C.CYAN) + c("   [H] HTML    — Color report, browser-ready           ", C.WHITE) + c("║", C.CYAN))
    print(c("  ║", C.CYAN) + c("   [X] XML     — Structured data format                ", C.WHITE) + c("║", C.CYAN))
    print(c("  ║", C.CYAN) + c("   [L] Log     — Append session summary to log file    ", C.WHITE) + c("║", C.CYAN))
    print(c("  ║", C.CYAN) + c("   [A] All     — Export in all formats                 ", C.WHITE) + c("║", C.CYAN))
    print(c("  ║", C.CYAN) + c("   [N] Skip    — Do not save                           ", C.WHITE) + c("║", C.CYAN))
    print(c("  ╚═══════════════════════════════════════════════════════╝", C.CYAN))
    print()

    choice = input(c("  [»] Export format [J/T/C/H/X/L/A/N]: ", C.YELLOW)).strip().upper()
    if choice in ("N", ""):
        print(c("  [i] Export skipped.", C.DIM))
        return

    directory = resolve_output_dir(prompt=True)

    if choice in ("J", "A"): export_json(proxies, directory, prefix)
    if choice in ("T", "A"): export_txt(proxies, directory, prefix + "_working")
    if choice in ("C", "A"): export_csv(proxies, directory, prefix)
    if choice in ("H", "A"): export_html(proxies, directory, prefix)
    if choice in ("X", "A"): export_xml(proxies, directory, prefix)
    if choice in ("L", "A"):
        lines = [f"OProxy v{VERSION} Session — {len(proxies)} checked, {len(alive)} alive"]
        for p in proxies:
            lines.append(
                f"{p.get('type','?')}://{p['host']}:{p['port']} | "
                f"{p.get('status','?')} | {p.get('latency_ms','—')}ms | "
                f"{p.get('anonymity','?')} | {p.get('country_code','?')} | {p.get('city','?')}"
            )
        log_session("\n".join(lines), directory)

    if choice not in ("J","T","C","H","X","L","A","N"):
        print(c("  [!] Invalid format. Skipping.", C.YELLOW))
