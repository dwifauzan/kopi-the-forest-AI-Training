"""Fitur dari klasifikasi_citra/fitur.py harus sama persis dengan kode di notebook training.

Fungsi notebook diambil langsung dari .ipynb (hanya definisi fungsinya; sel itu juga menjalankan
ekstraksi seluruh dataset). Kalau tes ini gagal, model akan menerima fitur yang berbeda dari saat training.
"""

import ast
import json
import os
import tempfile
import time
import unittest

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.color import rgb2hsv, rgb2lab
from skimage.feature import graycomatrix, graycoprops, local_binary_pattern

from klasifikasi_citra import ekstrak_fitur

PATH_NOTEBOOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "notebook", "klasifikasi_daun_kopi_rf_otomatis.ipynb")


def fungsi_notebook():
    """Jalankan hanya node FunctionDef dari sel yang berisi `def ekstrak(`; kembalikan namespace-nya."""
    with open(PATH_NOTEBOOK, encoding="utf-8") as f:
        sel = [c for c in json.load(f)["cells"] if c["cell_type"] == "code"]
    kode = next("".join(c["source"]) for c in sel if "def ekstrak(" in "".join(c["source"]))
    fungsi = [n for n in ast.parse(kode).body if isinstance(n, ast.FunctionDef)]
    ns = {"np": np, "Image": Image, "ndimage": ndimage, "rgb2hsv": rgb2hsv, "rgb2lab": rgb2lab,
          "local_binary_pattern": local_binary_pattern, "graycomatrix": graycomatrix,
          "graycoprops": graycoprops, "time": time, "UKURAN": 128}
    exec(compile(ast.Module(body=fungsi, type_ignores=[]), PATH_NOTEBOOK, "exec"), ns)
    return ns


def gambar_sintetis():
    """8 gambar tanpa EXIF: acak, bergradasi, polos, dan "daun hijau dengan bercak cokelat"."""
    acak = np.random.default_rng(42)
    x = np.linspace(0, 255, 200, dtype=np.float32)
    gradasi = np.stack(np.broadcast_arrays(x[None, :], x[:, None], 255 - x[None, :]), -1)
    daun = np.zeros((150, 180, 3)) + (40, 140, 50)
    daun[50:80, 60:100] = (120, 70, 30)
    daun[100:105, 20:25] = (10, 10, 10)
    return [
        acak.integers(0, 256, (128, 128, 3)), acak.integers(0, 256, (300, 200, 3)),
        acak.integers(80, 120, (64, 64, 3)), gradasi, gradasi[::-1],
        np.full((100, 100, 3), (30, 160, 40)), np.zeros((50, 50, 3)), daun,
    ]


class TestFiturSamaDenganNotebook(unittest.TestCase):
    def test_fitur_identik(self):
        nb = fungsi_notebook()
        with tempfile.TemporaryDirectory() as folder:
            for i, arr in enumerate(gambar_sintetis()):
                for ext in ("png", "jpg"):
                    path = os.path.join(folder, f"{i}.{ext}")
                    Image.fromarray(np.asarray(arr, dtype=np.uint8)).save(path)
                    with self.subTest(gambar=i, format=ext):
                        f = nb["ekstrak"](path)
                        harapan = np.hstack([f["warna"], f["tekstur"], f["bentuk"]])
                        with Image.open(path) as im:
                            hasil = ekstrak_fitur(im)
                        self.assertEqual(hasil.shape, (84,))
                        self.assertTrue(np.allclose(hasil, harapan, atol=1e-6))


if __name__ == "__main__":
    unittest.main()
