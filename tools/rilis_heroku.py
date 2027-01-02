"""Skrip fase release Heroku: migrasi Alembic lalu muat data katalog secara idempoten."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API_DIR = ROOT / "services" / "api"


def main() -> None:
    """Jalankan alembic upgrade head dan muat_data.py secara berurutan."""
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=str(API_DIR),
        check=True,
    )
    subprocess.run(
        [sys.executable, str(ROOT / "tools" / "muat_data.py")],
        cwd=str(API_DIR),
        check=True,
    )


if __name__ == "__main__":
    main()
