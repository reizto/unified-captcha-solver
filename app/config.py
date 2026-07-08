from __future__ import annotations
from pathlib import Path
import os, yaml

DEFAULT = Path(__file__).resolve().parents[1] / "config.example.yaml"

def load_config(path: str | None = None) -> dict:
    p = Path(path or os.getenv("UNIFIED_CAPTCHA_CONFIG", DEFAULT))
    data = yaml.safe_load(p.read_text())
    if os.getenv("CAPTCHA_API_KEY") is not None:
        data.setdefault("server", {})["api_key"] = os.getenv("CAPTCHA_API_KEY", "")
    return data
