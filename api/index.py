"""Vercel serverless WSGI entrypoint for Mahizhavarthini R's Flask Portfolio."""

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import create_app

app = create_app("production" if os.environ.get("SECRET_KEY") else "development")
