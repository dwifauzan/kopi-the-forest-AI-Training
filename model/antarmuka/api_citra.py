"""API HTTP (JSON) klasifikasi foto daun kopi untuk Laravel. Memakai Flask.

Endpoint:
    GET  /kesehatan   {"status": "ok", "model_dimuat": true/false}   (tanpa token)
    GET  /kelas       [{"kode", "nama"}, ...]
    POST /prediksi    multipart/form-data, field "gambar" (JPEG/PNG, maks 5 MB) -> keluaran prediksi()

Error selalu {"status": "error", "pesan": "..."}: 400 (file tidak ada / bukan gambar), 401 (token salah),
404, 405, 413 (lebih dari 5 MB), 503 (model gagal dimuat), 500.

Token: kalau variabel lingkungan KLASIFIKASI_TOKEN diisi, /kelas dan /prediksi wajib membawa
header X-API-Key yang sama.

Menjalankan:
    python main.py api-citra [--host 127.0.0.1] [--port 5002]      # lokal
    gunicorn -b 127.0.0.1:5002 antarmuka.api_citra:app              # produksi (dari folder model/)
"""

import hmac
import logging
import os

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from klasifikasi_citra import muat_model, prediksi

BATAS_UNGGAH = 5 * 1024 * 1024   # byte
log = logging.getLogger(__name__)


class ErrorApi(Exception):
    """Error yang dikirim ke klien apa adanya, dengan status HTTP tertentu."""

    def __init__(self, status, pesan):
        super().__init__(pesan)
        self.status = status


def buat_app(paket=None, token=None):
    """Buat aplikasi Flask.

    Parameter:
        paket: model yang sudah dimuat (untuk tes); kosong = muat_model() saat pertama dibutuhkan.
        token: token API; kosong = dari variabel lingkungan KLASIFIKASI_TOKEN (kosong juga = tanpa token).
    """
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = BATAS_UNGGAH
    app.json.ensure_ascii = False
    token = token if token is not None else os.environ.get("KLASIFIKASI_TOKEN", "").strip()

    def ambil_paket():
        """Model yang dipakai. Error: ErrorApi 503 kalau gagal dimuat."""
        if paket:
            return paket
        try:
            return muat_model()
        except Exception:
            log.exception("Model gagal dimuat")   # detail hanya di log server
            raise ErrorApi(503, "Model klasifikasi belum siap. Hubungi admin.") from None

    @app.before_request
    def cek_token():
        if token and request.path != "/kesehatan" and not hmac.compare_digest(
                request.headers.get("X-API-Key", "").encode(), token.encode()):
            raise ErrorApi(401, "Header X-API-Key tidak ada atau salah.")

    @app.get("/kesehatan")
    def kesehatan():
        try:
            dimuat = bool(ambil_paket())
        except ErrorApi:
            dimuat = False
        return {"status": "ok", "model_dimuat": dimuat}

    @app.get("/kelas")
    def kelas():
        p = ambil_paket()
        return jsonify([{"kode": str(k), "nama": p["nama_kelas"].get(k, str(k))} for k in p["kelas"]])

    @app.post("/prediksi")
    def prediksi_gambar():
        berkas = request.files.get("gambar")
        if berkas is None or not berkas.filename:
            raise ErrorApi(400, 'Kirim file gambar di field "gambar" (multipart/form-data).')
        p = ambil_paket()
        try:
            return prediksi(berkas.read(), p)
        except ValueError as e:
            raise ErrorApi(400, str(e)) from None

    @app.errorhandler(ErrorApi)
    def error_api(e):
        return {"status": "error", "pesan": str(e)}, e.status

    @app.errorhandler(HTTPException)
    def error_http(e):
        pesan = {404: "Endpoint tidak ditemukan.", 405: "Metode tidak didukung untuk endpoint ini.",
                 413: f"File terlalu besar (maksimal {BATAS_UNGGAH // 1024 // 1024} MB)."}
        return {"status": "error", "pesan": pesan.get(e.code, e.description)}, e.code

    @app.errorhandler(Exception)
    def error_lain(e):
        log.exception("Error tak terduga")
        return {"status": "error", "pesan": "Terjadi kesalahan di server."}, 500

    return app


def jalankan_server(host="127.0.0.1", port=5002):
    """Jalankan server pengembangan Flask (cukup untuk lokal dan demo)."""
    print(f"API klasifikasi citra berjalan di http://{host}:{port}/kesehatan  (Ctrl+C untuk berhenti)")
    app.run(host=host, port=port)


# Objek WSGI untuk gunicorn.
app = buat_app()
