<h1 align="center">🦉 OProxy</h1>

<p align="center"><b>Professional Proxy Intelligence Framework</b><br/>
HTTP/SOCKS check · bulk · fetch free proxies · anonymity · GeoIP · speed rating · filter · multi-export</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OProxy/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY.** Use proxies only where you are permitted to, and
> respect the terms of any source you fetch from.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · requires `requests`; SOCKS support needs `PySocks`.

OProxy is a one-stop **proxy checking and intelligence** framework. It validates
a single proxy or runs threaded **bulk checks** with retry logic, **fetches free
proxies** from built-in sources, detects **anonymity** level, performs cached
**GeoIP** lookup, rates **speed**, and offers **smart filtering / sorting**, a
**live statistics dashboard** and **multi-format export** (JSON / CSV / TXT). It
supports HTTP and SOCKS proxies, runs as an interactive menu or a non-interactive
CLI, and shows a live progress bar.

## 💭 Why I built this

A list of proxies is worthless until you know which ones are alive, how fast they
are, where they exit, and whether they actually hide your IP. Doing that by hand
is tedious and slow. I wanted one framework that fetches, checks in parallel with
retries, scores anonymity and speed, enriches with GeoIP, and lets me filter and
export the survivors — with a live dashboard so I can watch a big batch go.

## ✨ Features

- **Single & bulk** proxy checking (threaded, retry logic)
- **Fetch free proxies** from built-in sources
- **Anonymity detection** (transparent / anonymous / elite)
- **GeoIP** lookup with caching, **speed rating**
- **Smart filter & sort**; **live statistics dashboard** + progress bar
- **Multi-format export** — JSON / CSV / TXT / HTML / XML
- HTTP and SOCKS (via PySocks) support
- Interactive menu TUI and a non-interactive CLI
- **Comparison** of two result files: died, new, slower, other exit address
- A web server that only shows its own page is not taken for a proxy

## ⚙️ Requirements

- **OS:** Linux (Debian / Owl OS / Ubuntu / Kali / Arch)
- **Python:** 3.8+
- **Python packages:** `requests`

## 📥 Install

```bash
git clone https://github.com/owlsecx/OProxy.git
cd OProxy
pip install .            # core (requires requests)
pip install '.[socks]'   # + PySocks for SOCKS proxies
# or: python3 -m oproxy
```

## 🚀 Usage

```bash
OProxy                                 # interactive menu
OProxy --check 1.2.3.4:8080             # check one proxy
OProxy --bulk proxies.txt --threads 50  # bulk check a list
OProxy --fetch                          # fetch free proxies
OProxy --sources                        # list built-in proxy sources
OProxy --bulk proxies.txt --baseline monday.json --html   # what changed since then
OProxy --compare monday.json today.json
```

## 🗂️ Project layout

A Python package (`oproxy/`): `deps` (requests / PySocks), `constants_config`,
`colour_design_system`, `global_state`, `config_manager`, `progress_bar`,
`banner_help`, `utilities`, `proxy_parser`, `build_proxy_dict`, `geo_lookup`,
`anonymity`, `core_checker`, `result_printer`, `export_engine`, the module files
(`module_single`, `module_bulk`, `module_fetch`, `module_filter`, `module_stats`,
`module_settings`, `module_compare`), `compare`, `htmlkit`, `signal_handler`, `cli_args`, `main_menu` and `entry_point`.

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OProxy/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
