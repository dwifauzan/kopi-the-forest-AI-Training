"""Uji API klasifikasi citra (antarmuka/api_citra.py) dengan Flask test client."""

import io
import os
import unittest
from unittest import mock

from antarmuka.api_citra import BATAS_UNGGAH, buat_app
from klasifikasi_citra import muat_model
from klasifikasi_citra.prediksi import PATH_MODEL
from tests.test_citra_prediksi import bytes_gambar


@unittest.skipUnless(os.path.exists(PATH_MODEL), "file model belum ada")
class TestApiCitra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paket = muat_model()

    def setUp(self):
        self.klien = buat_app(self.paket, token="").test_client()

    def kirim(self, data, klien=None, **kw):
        return (klien or self.klien).post("/prediksi", data=data, content_type="multipart/form-data", **kw)

    def cek_error(self, r, status):
        self.assertEqual(r.status_code, status)
        self.assertEqual(r.json["status"], "error")
        self.assertTrue(r.json["pesan"])

    def test_kesehatan_dan_kelas(self):
        self.assertEqual(self.klien.get("/kesehatan").json, {"status": "ok", "model_dimuat": True})
        kelas = self.klien.get("/kelas").json
        self.assertEqual([k["kode"] for k in kelas], list(self.paket["kelas"]))
        self.assertIn({"kode": "Healthy", "nama": "Sehat"}, kelas)

    def test_gambar_valid(self):
        r = self.kirim({"gambar": (io.BytesIO(bytes_gambar("JPEG")), "daun.jpg")})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(set(r.json), {"prediksi", "yakin", "ambang_yakin", "peringkat"})
        self.assertEqual(set(r.json["prediksi"]), {"kode", "nama", "probabilitas"})
        self.assertEqual(len(r.json["peringkat"]), 5)

    def test_tanpa_file(self):
        self.cek_error(self.kirim({}), 400)
        self.cek_error(self.kirim({"lain": (io.BytesIO(bytes_gambar()), "daun.png")}), 400)

    def test_file_teks(self):
        self.cek_error(self.kirim({"gambar": (io.BytesIO(b"halo"), "catatan.txt")}), 400)

    def test_terlalu_besar(self):
        self.cek_error(self.kirim({"gambar": (io.BytesIO(b"0" * (BATAS_UNGGAH + 1)), "besar.jpg")}), 413)

    def test_token(self):
        klien = buat_app(self.paket, token="rahasia").test_client()
        berkas = lambda: {"gambar": (io.BytesIO(bytes_gambar()), "daun.png")}
        self.cek_error(self.kirim(berkas(), klien), 401)
        self.cek_error(self.kirim(berkas(), klien, headers={"X-API-Key": "salah"}), 401)
        self.cek_error(klien.get("/kelas"), 401)
        self.assertEqual(self.kirim(berkas(), klien, headers={"X-API-Key": "rahasia"}).status_code, 200)
        self.assertEqual(klien.get("/kesehatan").status_code, 200)   # health check tanpa token

    def test_model_gagal_dimuat(self):
        with mock.patch("antarmuka.api_citra.muat_model", side_effect=OSError("hilang")), \
                self.assertLogs("antarmuka.api_citra", "ERROR"):
            klien = buat_app(token="").test_client()
            self.assertEqual(klien.get("/kesehatan").json["model_dimuat"], False)
            self.cek_error(self.kirim({"gambar": (io.BytesIO(bytes_gambar()), "daun.png")}, klien), 503)

    def test_endpoint_tidak_ada(self):
        self.cek_error(self.klien.get("/tidak-ada"), 404)
        self.cek_error(self.klien.get("/prediksi"), 405)


if __name__ == "__main__":
    unittest.main()
