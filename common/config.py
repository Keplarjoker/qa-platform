"""测试侧全局配置：从环境变量 / .env 读取，不在代码里硬编码地址和账号。"""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")
QA_USERNAME = os.getenv("QA_USERNAME", "syc")
QA_PASSWORD = os.getenv("QA_PASSWORD", "123456")
TIMEOUT = int(os.getenv("TIMEOUT", "10"))
