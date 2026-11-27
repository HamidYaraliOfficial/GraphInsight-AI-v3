"""Global settings for GraphInsight AI."""
from __future__ import annotations

import os
from pathlib import Path

APP_NAME = "GraphInsight AI"
VERSION = "1.2.0"
AUTHOR_EN = "Hamid Yarali"
AUTHOR_FA = "حمید یارعلی"

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("GI_DATA_DIR", BASE_DIR / "data"))
UPLOAD_DIR = DATA_DIR / "uploads"
PROJECTS_DIR = DATA_DIR / "projects"
OUTPUT_DIR = DATA_DIR / "outputs"
LOG_DIR = BASE_DIR / "logs"
SAMPLE_DIR = BASE_DIR / "sample_charts"
ASSETS_DIR = BASE_DIR / "assets"
DB_PATH = DATA_DIR / "graphinsight.db"

MAX_UPLOAD_MB = int(os.getenv("GI_MAX_UPLOAD_MB", "50"))
MAX_IMAGE_PIXELS = int(os.getenv("GI_MAX_IMAGE_PIXELS", "40000000"))
ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp", ".svg", ".pdf"}

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8501

for _d in (DATA_DIR, UPLOAD_DIR, PROJECTS_DIR, OUTPUT_DIR, LOG_DIR):
    _d.mkdir(parents=True, exist_ok=True)
