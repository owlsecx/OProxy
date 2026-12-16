# ─── DEPENDENCY CHECK & INSTALL HINT ────────────────────────────────────────────
from __future__ import annotations

import sys

try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
except ImportError:
    print("[FATAL] requests not found. Run: pip install requests")
    sys.exit(1)

try:
    import socks
    SOCKS_AVAILABLE = True
except ImportError:
    SOCKS_AVAILABLE = False

try:
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except Exception:
    pass
