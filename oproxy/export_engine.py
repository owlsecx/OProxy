from __future__ import annotations

from collections import Counter
from datetime import datetime
import csv
import json

from .colour_design_system import C, c
from .constants_config import AUTHOR, TOOL_NAME, VERSION, WEBSITE
from .utilities import get_flag, get_stamp, output_path, resolve_output_dir

# ═══════════════════════════════════════════════════════════════
# EXPORT ENGINE
# ═══════════════════════════════════════════════════════════════


def _safe_write(path, func):
    try:
        func(path)
        print(c(f"  [✔] Saved: {path}", C.GREEN))
    except Exception as e:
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

def export_html(data, directory, prefix="oproxy"):
    path = output_path(directory, f"{prefix}_{get_stamp()}.html")
    alive   = [p for p in data if p.get("status") == "ALIVE"]
    dead    = [p for p in data if p.get("status") == "DEAD"]
    timeout = [p for p in data if p.get("status") == "TIMEOUT"]

    country_counts = Counter(p.get("country","Unknown") for p in alive)
    type_counts    = Counter(p.get("type","http").upper() for p in alive)
    anon_counts    = Counter(p.get("anonymity","unknown") for p in alive)

    rows = ""
    for p in data:
        st = p.get("status","DEAD")
        sc = {"ALIVE":"#2ecc71","DEAD":"#e74c3c","TIMEOUT":"#f39c12"}.get(st,"#888")
        an = p.get("anonymity","unknown")
        ac = {"elite":"#2ecc71","anonymous":"#f1c40f","transparent":"#e74c3c"}.get(an,"#888")
        lat = p.get("latency_ms","")
        lc  = "#2ecc71" if lat and lat < 500 else "#f1c40f" if lat and lat < 1500 else "#e74c3c"
        flag = get_flag(p.get("country_code",""))
        rows += f"""<tr>
          <td><span style="color:{sc};font-weight:bold">{st}</span></td>
          <td>{p['host']}:{p['port']}</td>
          <td style="color:#9b59b6;font-weight:bold">{p.get('type','http').upper()}</td>
          <td><span style="color:{ac}">{an.title()}</span></td>
          <td style="color:{lc}">{f'{lat}ms' if lat else '—'}</td>
          <td>{p.get('speed_label','').title()}</td>
          <td>{flag} {p.get('country','')}</td>
          <td>{p.get('city','')}</td>
          <td>{p.get('isp','')}</td>
          <td>{p.get('checked_at','')}</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>OProxy Report — {datetime.now().strftime('%Y-%m-%d %H:%M')}</title>
  <style>
    :root {{--bg:#0d1117;--bg2:#161b22;--bg3:#21262d;--border:#30363d;
            --text:#e6edf3;--dim:#8b949e;--green:#2ecc71;--red:#e74c3c;
            --yellow:#f39c12;--cyan:#56b6c2;--purple:#9b59b6;--blue:#58a6ff}}
    * {{box-sizing:border-box;margin:0;padding:0}}
    body {{font-family:'Courier New',monospace;background:var(--bg);color:var(--text);padding:24px}}
    h1 {{font-size:2em;color:var(--cyan);margin-bottom:4px}}
    .sub {{color:var(--dim);margin-bottom:24px;font-size:.9em}}
    .stats {{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:24px}}
    .stat {{background:var(--bg2);border:1px solid var(--border);border-radius:8px;
            padding:16px 24px;text-align:center;min-width:120px}}
    .stat .num {{font-size:2em;font-weight:bold}}
    .stat .lbl {{font-size:.8em;color:var(--dim);margin-top:4px}}
    .alive {{color:var(--green)}} .dead {{color:var(--red)}} .timeout{{color:var(--yellow)}}
    .filter-bar {{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}}
    .filter-bar input,.filter-bar select {{
      background:var(--bg2);border:1px solid var(--border);color:var(--text);
      padding:6px 12px;border-radius:4px;font-family:inherit;font-size:.85em}}
    table {{width:100%;border-collapse:collapse;font-size:.82em}}
    th {{background:var(--bg3);padding:10px 8px;text-align:left;
         border-bottom:2px solid var(--border);color:var(--cyan);position:sticky;top:0}}
    td {{padding:8px 8px;border-bottom:1px solid var(--border)}}
    tr:hover td {{background:var(--bg2)}}
    .badge {{display:inline-block;padding:2px 8px;border-radius:12px;font-size:.78em;font-weight:bold}}
    footer {{margin-top:24px;color:var(--dim);font-size:.8em;text-align:center}}
    .scroll-wrap {{max-height:70vh;overflow-y:auto;border:1px solid var(--border);border-radius:8px}}
  </style>
</head>
<body>
  <h1>🦉 OProxy Report</h1>
  <div class="sub">Generated by OProxy v{VERSION} | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {WEBSITE}</div>
  <div class="stats">
    <div class="stat"><div class="num">{len(data)}</div><div class="lbl">Total Checked</div></div>
    <div class="stat"><div class="num alive">{len(alive)}</div><div class="lbl">Alive</div></div>
    <div class="stat"><div class="num dead">{len(dead)}</div><div class="lbl">Dead</div></div>
    <div class="stat"><div class="num timeout">{len(timeout)}</div><div class="lbl">Timeout</div></div>
    <div class="stat"><div class="num" style="color:var(--cyan)">{round(len(alive)/max(len(data),1)*100,1)}%</div><div class="lbl">Success Rate</div></div>
    <div class="stat"><div class="num" style="color:var(--purple)">{len(country_counts)}</div><div class="lbl">Countries</div></div>
  </div>
  <div class="filter-bar">
    <input type="text" id="searchBox" onkeyup="filterTable()" placeholder="🔍 Search...">
    <select id="statusFilter" onchange="filterTable()">
      <option value="">All Status</option>
      <option>ALIVE</option><option>DEAD</option><option>TIMEOUT</option>
    </select>
    <select id="typeFilter" onchange="filterTable()">
      <option value="">All Types</option>
      <option>HTTP</option><option>HTTPS</option><option>SOCKS4</option><option>SOCKS5</option>
    </select>
    <select id="anonFilter" onchange="filterTable()">
      <option value="">All Anonymity</option>
      <option>Elite</option><option>Anonymous</option><option>Transparent</option>
    </select>
  </div>
  <div class="scroll-wrap">
    <table id="proxyTable">
      <thead><tr>
        <th>Status</th><th>Host:Port</th><th>Type</th><th>Anonymity</th>
        <th>Latency</th><th>Speed</th><th>Country</th><th>City</th><th>ISP</th><th>Checked</th>
      </tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
  <footer>OProxy v{VERSION} · {AUTHOR} · {WEBSITE}</footer>
  <script>
    function filterTable() {{
      var search = document.getElementById('searchBox').value.toLowerCase();
      var status = document.getElementById('statusFilter').value;
      var type   = document.getElementById('typeFilter').value;
      var anon   = document.getElementById('anonFilter').value;
      var rows   = document.querySelectorAll('#proxyTable tbody tr');
      rows.forEach(function(row) {{
        var txt  = row.textContent;
        var show = txt.toLowerCase().includes(search)
                && (!status || txt.includes(status))
                && (!type   || txt.includes(type))
                && (!anon   || txt.includes(anon));
        row.style.display = show ? '' : 'none';
      }});
    }}
  </script>
</body>
</html>"""

    _safe_write(path, lambda p: open(p, "w", encoding="utf-8").write(html))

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
