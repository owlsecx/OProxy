from __future__ import annotations

import os

# ═══════════════════════════════════════════════════════════════
# CONSTANTS & CONFIG
# ═══════════════════════════════════════════════════════════════


VERSION        = "2.0.0"
TOOL_NAME      = "OProxy"
AUTHOR         = "khaled.s.haddad"
WEBSITE        = "owlsec.org"
CONFIG_FILE    = os.path.expanduser("~/.oproxy.conf")
DEFAULT_TIMEOUT = 10
DEFAULT_THREADS = 50
MAX_THREADS     = 200
MAX_RETRIES     = 2
FETCH_LIMIT     = 2000

TEST_URLS = [
    "http://httpbin.org/ip",
    "http://ip-api.com/json",
    "http://checkip.amazonaws.com",
]

# these answer with the address they see; another --test-url may answer anything
IP_URLS = tuple(TEST_URLS)

ANONYMITY_HEADERS = [
    "Via", "X-Forwarded-For", "Forwarded-For", "X-Forwarded",
    "Forwarded", "Client-Ip", "Forwarded-For-Ip", "X-Proxy-Id",
    "X-Real-Ip", "Proxy-Connection", "X-Via", "X-Originating-Ip",
]

USER_AGENTS = [
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Safari/605.1.15",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0",
]

PROXY_SOURCES = [
    {"name": "ProxyScrape HTTP",       "url": "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=5000&country=all&ssl=all&anonymity=all", "type": "http",   "parse": "lines"},
    {"name": "ProxyScrape HTTPS",      "url": "https://api.proxyscrape.com/v2/?request=getproxies&protocol=https&timeout=5000&country=all",                     "type": "https",  "parse": "lines"},
    {"name": "ProxyScrape SOCKS4",     "url": "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks4&timeout=5000&country=all",                    "type": "socks4", "parse": "lines"},
    {"name": "ProxyScrape SOCKS5",     "url": "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks5&timeout=5000&country=all",                    "type": "socks5", "parse": "lines"},
    {"name": "TheSpeedX HTTP",         "url": "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt",                                         "type": "http",   "parse": "lines"},
    {"name": "TheSpeedX SOCKS4",       "url": "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/socks4.txt",                                       "type": "socks4", "parse": "lines"},
    {"name": "TheSpeedX SOCKS5",       "url": "https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/socks5.txt",                                       "type": "socks5", "parse": "lines"},
    {"name": "clarketm HTTP",          "url": "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",                                "type": "http",   "parse": "lines"},
    {"name": "hookzof SOCKS5",         "url": "https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt",                                         "type": "socks5", "parse": "lines"},
    {"name": "monosans HTTP",          "url": "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",                                    "type": "http",   "parse": "lines"},
    {"name": "monosans SOCKS5",        "url": "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",                                  "type": "socks5", "parse": "lines"},
    {"name": "ShiftyTR HTTP",          "url": "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",                                          "type": "http",   "parse": "lines"},
    {"name": "ShiftyTR HTTPS",         "url": "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/https.txt",                                         "type": "https",  "parse": "lines"},
    {"name": "ShiftyTR SOCKS4",        "url": "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks4.txt",                                        "type": "socks4", "parse": "lines"},
    {"name": "ShiftyTR SOCKS5",        "url": "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks5.txt",                                        "type": "socks5", "parse": "lines"},
    {"name": "jetkai HTTP",            "url": "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt",                   "type": "http",   "parse": "lines"},
    {"name": "jetkai SOCKS5",          "url": "https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-socks5.txt",                 "type": "socks5", "parse": "lines"},
    {"name": "mmpx12 HTTP",            "url": "https://raw.githubusercontent.com/mmpx12/proxy-list/master/http.txt",                                            "type": "http",   "parse": "lines"},
    {"name": "mmpx12 SOCKS5",          "url": "https://raw.githubusercontent.com/mmpx12/proxy-list/master/socks5.txt",                                          "type": "socks5", "parse": "lines"},
    {"name": "roosterkid HTTP",        "url": "https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt",                                  "type": "https",  "parse": "lines"},
]

SPEED_LABELS = {
    "blazing":  (0,    300),
    "fast":     (300,  800),
    "moderate": (800,  2000),
    "slow":     (2000, 5000),
    "crawling": (5000, 99999),
}

COUNTRY_FLAGS = {
    "US": "🇺🇸", "DE": "🇩🇪", "FR": "🇫🇷", "GB": "🇬🇧", "NL": "🇳🇱",
    "RU": "🇷🇺", "CN": "🇨🇳", "JP": "🇯🇵", "KR": "🇰🇷", "IN": "🇮🇳",
    "BR": "🇧🇷", "CA": "🇨🇦", "AU": "🇦🇺", "SG": "🇸🇬", "HK": "🇭🇰",
    "TR": "🇹🇷", "UA": "🇺🇦", "PL": "🇵🇱", "SE": "🇸🇪", "IT": "🇮🇹",
    "ES": "🇪🇸", "ID": "🇮🇩", "TH": "🇹🇭", "VN": "🇻🇳", "MX": "🇲🇽",
    "AR": "🇦🇷", "CL": "🇨🇱", "ZA": "🇿🇦", "NG": "🇳🇬", "EG": "🇪🇬",
    "JO": "🇯🇴", "SA": "🇸🇦", "AE": "🇦🇪", "IR": "🇮🇷", "IQ": "🇮🇶",
    "PK": "🇵🇰", "BD": "🇧🇩", "PH": "🇵🇭", "MY": "🇲🇾", "RO": "🇷🇴",
    "CZ": "🇨🇿", "HU": "🇭🇺", "AT": "🇦🇹", "CH": "🇨🇭", "BE": "🇧🇪",
}
