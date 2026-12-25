"""Uji kontrak OpenAPI 3.1.0, drift ekspor_openapi, dan smoke test Schemathesis."""

from __future__ import annotations

import json
import subprocess
import sys

import schemathesis
from hypothesis import HealthCheck, given, settings

from agen.adaptor_palsu import AdaptorPalsu
from main import buat_aplikasi
from tests.bantu import ROOT_DIR

ENDPOINT_WAJIB: frozenset[tuple[str, str]] = frozenset(
    {
        ("GET", "/sehat"),
        ("POST", "/v1/sesi"),
        ("DELETE", "/v1/sesi"),
        ("GET", "/v1/paket"),
        ("GET", "/v1/paket/{jenis}/{versi}"),
        ("POST", "/v1/rencana"),
        ("GET", "/v1/rencana/{id}"),
        ("POST", "/v1/asisten/tafsir"),
        ("POST", "/v1/bahan-dilarang"),
        ("POST", "/v1/snapshot"),
        ("POST", "/v1/persetujuan"),
        ("POST", "/v1/persetujuan/{kunci_idempotensi}/tarik"),
        ("GET", "/v1/pesanan"),
        ("POST", "/v1/pesanan/{pesanan_id}/batal"),
        ("POST", "/v1/pesanan/{pesanan_id}/item/{item_id}/lewati"),
        ("GET", "/v1/rujukan"),
        ("POST", "/v1/rujukan/{rujukan_id}/kirim-ulang"),
        ("GET", "/m/{token}"),
        ("POST", "/m/{token}/aksi"),
        ("POST", "/sim/webhook/{peran}"),
    }
)


def test_openapi_310_lengkap_20_endpoint_dan_tanpa_drift() -> None:
    path_openapi = ROOT_DIR / "packages" / "kontrak" / "openapi.json"
    skema = json.loads(path_openapi.read_text(encoding="utf-8"))
    assert skema["openapi"] == "3.1.0"

    ditemukan: set[tuple[str, str]] = set()
    operation_ids: list[str] = []
    for jalur, ops in skema["paths"].items():
        for metode, detail in ops.items():
            if metode.upper() in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                ditemukan.add((metode.upper(), jalur))
                operation_ids.append(str(detail["operationId"]))

    assert ditemukan == ENDPOINT_WAJIB
    assert len(operation_ids) == 20
    assert len(set(operation_ids)) == 20

    hasil = subprocess.run(
        [sys.executable, str(ROOT_DIR / "tools" / "ekspor_openapi.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert hasil.returncode == 0, hasil.stderr or hasil.stdout


def test_schemathesis_smoke_non_destruktif(engine) -> None:
    del engine
    app = buat_aplikasi(penafsir=AdaptorPalsu())
    schema = schemathesis.openapi.from_asgi("/openapi.json", app)
    ops_aman = (
        ("GET", "/sehat"),
        ("GET", "/v1/paket"),
        ("GET", "/v1/paket/{jenis}/{versi}"),
        ("GET", "/m/{token}"),
    )

    def _buat_pemeriksa(op, metode: str, jalur: str):
        kecuali = [
            schemathesis.checks.not_a_server_error,
            schemathesis.checks.response_headers_conformance,
        ]
        # Token mitra acak yang tidak terdaftar memang dijawab 410 (T-06/T-11),
        # bukan 2xx; status_code_conformance dan schema check tetap aktif.
        if jalur == "/m/{token}":
            kecuali.append(schemathesis.checks.positive_data_acceptance)

        @settings(
            max_examples=3,
            derandomize=True,
            deadline=None,
            suppress_health_check=[HealthCheck.too_slow, HealthCheck.filter_too_much],
        )
        @given(case=op.as_strategy())
        def _cek(case) -> None:
            resp = case.call()
            assert resp.status_code < 500, f"{metode} {jalur} -> {resp.status_code}: {resp.text}"
            case.validate_response(resp, excluded_checks=tuple(kecuali))

        return _cek

    for metode, jalur in ops_aman:
        _buat_pemeriksa(schema[jalur][metode], metode, jalur)()
