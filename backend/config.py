"""健身Agent 后端配置"""
from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

# ─── LLM ──────────────────────────────────────────────
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
LLM_MODEL = "deepseek-chat"

# ─── 路径 ─────────────────────────────────────────────
PROJECT_DIR = Path(__file__).parent
DATA_DIR = PROJECT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# ─── 服务 ─────────────────────────────────────────────
HOST = "0.0.0.0"
PORT = 8010

# ─── Agent 配置 ───────────────────────────────────────
AGENT_CONFIG = {
    "max_iterations": 8,
    "temperature": 0.7,
    "verbose": False,
}
