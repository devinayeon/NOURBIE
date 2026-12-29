"""Ekspor skema OpenAPI 3.1 dari aplikasi FastAPI NOURBIE."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API_DIR = ROOT / "services" / "api"
OUTPUT_PATH = ROOT / "packages" / "kontrak" / "openapi.json"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from main import buat_aplikasi  # noqa: E402


def hasilkan_bytes_openapi() -> bytes:
    """Serialisasi skema OpenAPI secara kanonik dalam UTF-8 LF."""
    aplikasi = buat_aplikasi()
    teks = json.dumps(aplikasi.openapi(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    return teks.encode("utf-8")


def main(argv: list[str] | None = None) -> int:
    """Tulis atau verifikasi kesesuaian packages/kontrak/openapi.json."""
    parser = argparse.ArgumentParser(description="Ekspor atau cek drift OpenAPI 3.1 NOURBIE.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Periksa apakah packages/kontrak/openapi.json cocok tanpa menulis ulang.",
    )
    args = parser.parse_args(argv)

    baru = hasilkan_bytes_openapi()
    if args.check:
        if not OUTPUT_PATH.is_file():
            print(f"OpenAPI belum ada: {OUTPUT_PATH}", file=sys.stderr)
            return 1
        lama = OUTPUT_PATH.read_bytes()
        if lama != baru:
            print(
                f"OpenAPI drift terdeteksi pada {OUTPUT_PATH}. "
                "Jalankan tools/ekspor_openapi.py untuk memperbarui.",
                file=sys.stderr,
            )
            return 1
        print(f"OpenAPI cocok: {OUTPUT_PATH}")
        return 0

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_bytes(baru)
    print(f"OpenAPI diekspor ke: {OUTPUT_PATH} ({len(baru)} byte)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
