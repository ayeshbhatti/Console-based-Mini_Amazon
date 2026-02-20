"""
storage.py
Small helper for persistent JSON storage.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List


class Storage:
    """
    Minimal JSON storage helper.
    - Ensures directories exist
    - Creates default content if file doesn't exist
    - Reads/writes UTF-8 JSON
    """

    def __init__(self, data_dir: str = "data") -> None:
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)

    def path(self, filename: str) -> str:
        return os.path.join(self.data_dir, filename)

    def read_json(self, filename: str, default: Any) -> Any:
        fp = self.path(filename)
        if not os.path.exists(fp):
            self.write_json(filename, default)
            return default
        try:
            with open(fp, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            # If file is corrupted, don't crash: restore default
            self.write_json(filename, default)
            return default

    def write_json(self, filename: str, data: Any) -> None:
        fp = self.path(filename)
        tmp = fp + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, fp)
