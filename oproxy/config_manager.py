from __future__ import annotations

import configparser
import os

from .constants_config import CONFIG_FILE, DEFAULT_THREADS, DEFAULT_TIMEOUT, MAX_RETRIES
from .global_state import session_config

# ═══════════════════════════════════════════════════════════════
# CONFIG MANAGER
# ═══════════════════════════════════════════════════════════════


class ConfigManager:
    def __init__(self, path=CONFIG_FILE):
        self.path = path
        self.cfg  = configparser.ConfigParser()

    def load(self):
        if os.path.exists(self.path):
            self.cfg.read(self.path)
            sec = self.cfg["oproxy"] if "oproxy" in self.cfg else {}
            session_config["output_dir"]   = sec.get("output_dir", os.getcwd())
            session_config["timeout"]      = int(sec.get("timeout", DEFAULT_TIMEOUT))
            session_config["threads"]      = int(sec.get("threads", DEFAULT_THREADS))
            session_config["retries"]      = int(sec.get("retries", MAX_RETRIES))
            session_config["detect_anon"]  = sec.get("detect_anon", "true").lower() == "true"
            session_config["auto_geo"]     = sec.get("auto_geo", "true").lower() == "true"

    def save(self):
        self.cfg["oproxy"] = {k: str(v) for k, v in session_config.items()}
        try:
            with open(self.path, "w") as f:
                self.cfg.write(f)
        except Exception:
            pass

    def reset(self):
        if os.path.exists(self.path):
            os.remove(self.path)
        session_config.update({
            "output_dir": os.getcwd(),
            "timeout":    DEFAULT_TIMEOUT,
            "threads":    DEFAULT_THREADS,
            "retries":    MAX_RETRIES,
            "detect_anon": True,
            "auto_geo":   True,
        })
