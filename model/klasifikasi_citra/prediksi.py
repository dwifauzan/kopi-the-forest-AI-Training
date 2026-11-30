"""Muat model Random Forest (.joblib dari notebook) dan klasifikasikan satu gambar daun kopi.

    from klasifikasi_citra import prediksi
    with open("daun.jpg", "rb") as f:
        hasil = prediksi(f.read())
    # {"prediksi": {"kode", "nama", "probabilitas"}, "yakin", "ambang_yakin", "peringkat": [...]}
"""

import functools
import importlib.metadata
import io
import os
import warnings

import joblib
from PIL import Image, ImageOps

from .fitur import ekstrak_fitur

PATH_MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_tersimpan", "rf_daun_kopi.joblib")
BATAS_PIKSEL = 40_000_000   # foto HP 50 MP pun jarang lebih; mencegah "bom dekompresi"
FORMAT_DITERIMA = ("JPEG", "PNG")

Image.MAX_IMAGE_PIXELS = BATAS_PIKSEL


@functools.lru_cache(maxsize=None)
def muat_model(path=None):
    """Muat paket .joblib sekali saja (hasilnya disimpan di cache per path).

    Kalau paket menyimpan "versi_library" dan ada yang berbeda dengan yang terpasang,
    tampilkan peringatan: model bisa gagal dimuat atau memberi hasil berbeda.

    Error:
        OSError kalau file tidak ada; error joblib/pickle kalau file rusak atau versi tidak cocok.
    """
    paket = joblib.load(path or PATH_MODEL)
    beda = []
    for nama, versi in (paket.get("versi_library") or {}).items():
        try:
            terpasang = importlib.metadata.version(nama)
        except importlib.metadata.PackageNotFoundError:
            terpasang = "tidak terpasang"
        if terpasang != versi:
            beda.append(f"{nama} {terpasang} (training: {versi})")
    if beda:
        warnings.warn("Versi library berbeda dengan saat training: " + ", ".join(beda), stacklevel=2)
    return paket


def buka_gambar(data):
    """Buka bytes sebagai gambar JPEG/PNG yang sudah diputar sesuai EXIF.

    Error:
        ValueError kalau bukan JPEG/PNG, rusak, kosong, atau terlalu besar.
    """
    if not data:
        raise ValueError("File gambar kosong.")
    try:
        with Image.open(io.BytesIO(data)) as im:
            format_, ukuran = im.format, im.size
            im.verify()
        if format_ not in FORMAT_DITERIMA:
            raise ValueError(f"Format {format_} tidak didukung. Gunakan JPEG atau PNG.")
        if ukuran[0] * ukuran[1] > BATAS_PIKSEL:
            raise ValueError(f"Gambar terlalu besar ({ukuran[0]}x{ukuran[1]} piksel).")
        im = Image.open(io.BytesIO(data))   # verify() membuat objek tidak bisa dipakai lagi
        im.load()
        return ImageOps.exif_transpose(im)
    except ValueError:
        raise
    except Exception:   # Pillow memakai banyak jenis error untuk file rusak
        raise ValueError("File bukan gambar JPEG/PNG yang valid.") from None


def prediksi(data, paket=None):
    """Klasifikasikan satu gambar daun kopi.

    Parameter:
        data: isi file gambar (bytes), JPEG atau PNG.
        paket: hasil muat_model(); kosong = model bawaan.

    Mengembalikan:
        {"prediksi": {"kode", "nama", "probabilitas"}, "yakin": bool, "ambang_yakin": float,
         "peringkat": [{"kode", "nama", "probabilitas"}, ...]} urut dari probabilitas terbesar.

    Error:
        ValueError (pesan berbahasa Indonesia) kalau masukan bukan gambar yang valid.
    """
    paket = paket or muat_model()
    x = ekstrak_fitur(buka_gambar(data), paket["ukuran"])[None, :]
    prob = paket["model"].predict_proba(x)[0]
    peringkat = sorted(
        ({"kode": str(k), "nama": paket["nama_kelas"].get(k, str(k)), "probabilitas": float(p)}
         for k, p in zip(paket["kelas"], prob)),
        key=lambda h: h["probabilitas"], reverse=True)
    ambang = float(paket["ambang_yakin"])
    return {"prediksi": peringkat[0], "yakin": peringkat[0]["probabilitas"] >= ambang,
            "ambang_yakin": ambang, "peringkat": peringkat}
