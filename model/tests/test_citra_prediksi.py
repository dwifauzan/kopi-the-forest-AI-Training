"""Uji klasifikasi_citra.prediksi: bentuk keluaran dan penolakan masukan yang bukan gambar."""

import io
import os
import unittest
from unittest import mock

import numpy as np
from PIL import Image

from klasifikasi_citra import muat_model, prediksi
from klasifikasi_citra.prediksi import PATH_MODEL


def bytes_gambar(format_="PNG", ukuran=(160, 120)):
    """Gambar "daun hijau dengan bercak cokelat" sebagai bytes."""
    arr = np.zeros((ukuran[1], ukuran[0], 3), dtype=np.uint8) + np.array([40, 140, 50], dtype=np.uint8)
    arr[30:60, 40:90] = (120, 70, 30)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format_)
    return buf.getvalue()


@unittest.skipUnless(os.path.exists(PATH_MODEL), "file model belum ada")
class TestPrediksi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paket = muat_model()

    def test_bentuk_keluaran(self):
        for format_ in ("PNG", "JPEG"):
            with self.subTest(format=format_):
                out = prediksi(bytes_gambar(format_), self.paket)
                self.assertEqual(set(out), {"prediksi", "yakin", "ambang_yakin", "peringkat"})
                self.assertEqual(out["prediksi"], out["peringkat"][0])
                self.assertEqual(sorted(h["kode"] for h in out["peringkat"]), sorted(self.paket["kelas"]))
                prob = [h["probabilitas"] for h in out["peringkat"]]
                self.assertAlmostEqual(sum(prob), 1.0, places=6)
                self.assertEqual(prob, sorted(prob, reverse=True))
                self.assertEqual(out["yakin"], prob[0] >= out["ambang_yakin"])
                self.assertEqual(out["ambang_yakin"], 0.6)

    def test_model_dimuat_sekali(self):
        self.assertIs(muat_model(), muat_model())

    def test_bukan_gambar_ditolak(self):
        gif = io.BytesIO()
        Image.new("RGB", (10, 10)).save(gif, "GIF")
        for data in (b"", b"bukan gambar", bytes_gambar()[:100], gif.getvalue()):
            with self.subTest(data=data[:12]), self.assertRaises(ValueError):
                prediksi(data, self.paket)

    def test_gambar_terlalu_besar_ditolak(self):
        with mock.patch("klasifikasi_citra.prediksi.BATAS_PIKSEL", 100), \
                self.assertRaisesRegex(ValueError, "terlalu besar"):
            prediksi(bytes_gambar(), self.paket)


if __name__ == "__main__":
    unittest.main()
