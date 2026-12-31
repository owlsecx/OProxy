from __future__ import annotations

# ═══════════════════════════════════════════════════════════════
# PROXY PARSER
# ═══════════════════════════════════════════════════════════════


def parse_proxy(raw):
    """
    Parse all common proxy formats:
      host:port
      type://host:port
      type://user:pass@host:port
      host:port:user:pass
    """
    if not raw:
        return None
    raw = raw.strip()
    if not raw or raw.startswith("#"):
        return None

    ptype  = "http"
    host   = ""
    port   = ""
    user   = ""
    passwd = ""

    if "://" in raw:
        scheme, rest = raw.split("://", 1)
        ptype = scheme.lower().strip()
        if "@" in rest:
            creds, hostpart = rest.rsplit("@", 1)
            if ":" in creds:
                user, passwd = creds.split(":", 1)
            rest = hostpart
        if ":" in rest:
            host, port = rest.rsplit(":", 1)
        else:
            host = rest
    elif raw.count(":") == 3:
        parts  = raw.split(":")
        host, port, user, passwd = parts
    elif raw.count(":") == 1:
        host, port = raw.split(":", 1)
    else:
        return None

    host = host.strip()
    port = str(port).strip()

    if not host:
        return None
    try:
        port_int = int(port)
        if not (1 <= port_int <= 65535):
            return None
    except (ValueError, TypeError):
        return None

    if ptype not in ("http", "https", "socks4", "socks5"):
        ptype = "http"

    return {
        "host":     host,
        "port":     port_int,
        "type":     ptype,
        "user":     user,
        "password": passwd,
    }
