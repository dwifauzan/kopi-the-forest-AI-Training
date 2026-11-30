"""Pintu masuk klasifikasi penyakit daun kopi (fitur citra + Random Forest).

    python main.py tes                                         # semua unit test
    python main.py prediksi FOTO.jpg [FOTO2.png ...]           # klasifikasi foto dari terminal
    python main.py api-citra [--host 127.0.0.1] [--port 5002]  # API JSON untuk Laravel

Logikanya ada di:
    klasifikasi_citra/  ekstraksi fitur, muat model, prediksi
    antarmuka/          API Flask (api_citra.py)
    notebook/           notebook training di Google Colab
    tests/              unit test
"""

import argparse
import os
import sys
import unittest

FOLDER = os.path.dirname(os.path.abspath(__file__))


def jalankan_tes():
    """Jalankan semua file tests/test_*.py. Mengembalikan True kalau semua lulus."""
    suite = unittest.defaultTestLoader.discover(os.path.join(FOLDER, "tests"), pattern="test_*.py",
                                                top_level_dir=FOLDER)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def jalankan_prediksi(daftar_path):
    """Klasifikasikan foto dari terminal. Mengembalikan False kalau ada file yang gagal."""
    from klasifikasi_citra import prediksi

    berhasil = True
    for path in daftar_path:
        try:
            with open(path, "rb") as f:
                out = prediksi(f.read())
        except (OSError, ValueError) as e:
            print(f"{path}: gagal: {e}")
            berhasil = False
            continue
        status = "yakin" if out["yakin"] else "TIDAK YAKIN, periksa ke ahli"
        print(f"{path}: {out['prediksi']['nama']} ({out['prediksi']['probabilitas']:.0%}, {status})")
        for h in out["peringkat"]:
            print(f"   {h['nama']:28s} {h['probabilitas']:.1%}")
    return berhasil


def jalankan_api_citra(host="127.0.0.1", port=5002):
    """Jalankan API klasifikasi citra (diimpor di sini supaya `tes` tetap cepat dimulai)."""
    from antarmuka.api_citra import jalankan_server
    jalankan_server(host, port)


def buat_parser():
    """Susun argumen baris perintah. Setiap subperintah memanggil satu fungsi di atas."""
    parser = argparse.ArgumentParser(description="Klasifikasi penyakit daun kopi (Random Forest)")
    sub = parser.add_subparsers(dest="perintah", required=True)
    sub.add_parser("tes", help="jalankan semua unit test")
    p = sub.add_parser("prediksi", help="klasifikasi foto daun dari terminal")
    p.add_argument("path", nargs="+", metavar="FOTO", help="file JPEG/PNG")
    p = sub.add_parser("api-citra", help="jalankan API klasifikasi foto daun untuk Laravel")
    p.add_argument("--host", default="127.0.0.1", help="0.0.0.0 supaya bisa diakses dari perangkat lain")
    p.add_argument("--port", type=int, default=5002)
    return parser


def main(argv=None):
    """Jalankan subperintah. Kode keluar: 0 = berhasil, 1 = ada tes atau file yang gagal."""
    args = buat_parser().parse_args(argv)
    perintah = {
        "tes": jalankan_tes,
        "prediksi": lambda: jalankan_prediksi(args.path),
        "api-citra": lambda: jalankan_api_citra(args.host, args.port),
    }[args.perintah]
    return 1 if perintah() is False else 0


if __name__ == "__main__":
    sys.exit(main())
