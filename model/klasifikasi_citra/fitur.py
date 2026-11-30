"""Ekstraksi fitur citra daun kopi: warna, tekstur, dan bentuk bercak (84 angka).

Fungsi di sini disalin dari sel "6. Ekstraksi fitur" di notebook/klasifikasi_daun_kopi_rf_otomatis.ipynb
TANPA mengubah logika. Model hanya benar kalau fiturnya dihitung persis sama dengan saat training;
tests/test_citra_fitur.py membandingkan hasilnya dengan kode notebook.
Bedanya hanya muat_rgb(): menerima gambar PIL, bukan path file.
"""

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.color import rgb2hsv, rgb2lab
from skimage.feature import graycomatrix, graycoprops, local_binary_pattern

UKURAN = 128


def muat_rgb(gambar, ukuran=UKURAN):
    """Ubah gambar PIL ke array RGB float32 0..1 berukuran ukuran x ukuran."""
    return np.asarray(gambar.convert("RGB").resize((ukuran, ukuran), Image.BILINEAR), dtype=np.float32) / 255.0


def gray_world(rgb):
    """Normalisasi warna: rata-rata tiap kanal disamakan."""
    m = rgb.reshape(-1, 3).mean(0) + 1e-6
    return np.clip(rgb * (m.mean() / m), 0, 1)


def fitur_warna_global(rgb):
    """Rata-rata dan simpangan baku RGB/HSV gambar mentah (12 angka). Hanya untuk baseline di notebook."""
    hsv = rgb2hsv(rgb)
    return np.r_[rgb.mean((0, 1)), rgb.std((0, 1)), hsv.mean((0, 1)), hsv.std((0, 1))]


def fitur_warna(rgb_wb):
    """Histogram HSV (32) + persentil dan simpangan baku a*, b* Lab (8) = 40 angka."""
    hsv = rgb2hsv(rgb_wb)
    lab = rgb2lab(rgb_wb)
    hist_h = np.histogram(hsv[..., 0], bins=16, range=(0, 1))[0]
    hist_s = np.histogram(hsv[..., 1], bins=8, range=(0, 1))[0]
    hist_v = np.histogram(hsv[..., 2], bins=8, range=(0, 1))[0]
    hist = np.r_[hist_h, hist_s, hist_v] / hsv[..., 0].size
    a, b = lab[..., 1].ravel(), lab[..., 2].ravel()
    stat_lab = np.r_[[np.percentile(a, q) for q in (10, 50, 90)],
                     [np.percentile(b, q) for q in (10, 50, 90)], a.std(), b.std()]
    return np.r_[hist, stat_lab]


def fitur_tekstur(gray):
    """LBP R=1 (10) + LBP R=2 (18) + 5 properti GLCM x 2 jarak (10) = 38 angka."""
    g8 = (gray * 255).astype(np.uint8)
    lbp1 = local_binary_pattern(g8, P=8, R=1, method="uniform")
    lbp2 = local_binary_pattern(g8, P=16, R=2, method="uniform")
    h1 = np.histogram(lbp1, bins=10, range=(0, 10))[0] / lbp1.size
    h2 = np.histogram(lbp2, bins=18, range=(0, 18))[0] / lbp2.size
    q = (g8 // 8).astype(np.uint8)   # 32 tingkat keabuan
    glcm = graycomatrix(q, distances=[1, 3], angles=[0, np.pi/4, np.pi/2, 3*np.pi/4],
                        levels=32, symmetric=True, normed=True)
    props = [graycoprops(glcm, p).mean(1) for p in
             ("contrast", "dissimilarity", "homogeneity", "energy", "correlation")]
    return np.r_[h1, h2, np.ravel(props)]


def fitur_bentuk_bercak(rgb_wb):
    """Bercak = piksel yang tidak hijau (a* Lab tinggi) atau sangat gelap. 6 angka."""
    lab = rgb2lab(rgb_wb)
    L, a = lab[..., 0], lab[..., 1]
    masker = (a > np.percentile(a, 50) + 8) | (L < 20)
    masker = ndimage.binary_opening(masker, iterations=1)
    label, n = ndimage.label(masker)
    luas_total = masker.mean()
    if n:
        luas = np.bincount(label.ravel())[1:] / masker.size
        terbesar, rata2 = luas.max(), luas.mean()
        n_kecil = (luas < 0.002).sum()
        # kekompakan bercak terbesar: luas / luas kotak pembatas
        sl = ndimage.find_objects(label)[int(luas.argmax())]
        kotak = (sl[0].stop - sl[0].start) * (sl[1].stop - sl[1].start) / masker.size
        kompak = terbesar / kotak if kotak else 0
    else:
        terbesar = rata2 = kompak = 0.0; n_kecil = 0
    return np.r_[luas_total, n, n_kecil, terbesar, rata2, kompak]


def ekstrak_fitur(gambar, ukuran=UKURAN):
    """Fitur set "lengkap" untuk satu gambar PIL.

    Mengembalikan:
        np.ndarray 1D berisi 84 angka, urutan [warna, tekstur, bentuk], sama dengan
        prediksi() di sel 10 notebook.
    """
    rgb = muat_rgb(gambar, ukuran)
    wb = gray_world(rgb)
    gray = wb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    return np.hstack([fitur_warna(wb), fitur_tekstur(gray), fitur_bentuk_bercak(wb)])
