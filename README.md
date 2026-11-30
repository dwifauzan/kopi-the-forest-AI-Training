# Klasifikasi Penyakit Daun Kopi

Pengguna mengunggah **foto daun kopi**. Sistem mengekstrak fitur warna (setelah normalisasi gray-world),
tekstur (LBP, GLCM), dan bentuk bercak (84 angka), lalu Random Forest menebak kelasnya:
Cercospora, Karat daun, Penggorok daun (Miner), Phoma, atau Sehat.

Penjelasan lengkap alur training, cara kerja prediksi, API, dan hasil evaluasi:
[`model/docs/cara_kerja.md`](model/docs/cara_kerja.md).

## Struktur folder (`model/`)

```
model/
├── main.py                  pintu masuk: tes, prediksi dari terminal, API
├── klasifikasi_citra/
│   ├── fitur.py               ekstraksi fitur, IDENTIK dengan notebook
│   ├── prediksi.py            muat model (sekali) + prediksi dari bytes gambar
│   └── model_tersimpan/rf_daun_kopi.joblib
├── antarmuka/api_citra.py   API Flask untuk Laravel (port 5002)
├── notebook/                notebook training Google Colab
├── tests/                   unit test (fitur sama dengan notebook, prediksi, API)
├── docs/cara_kerja.md       workflow dan cara kerja model
└── requirements.txt         versi library dipin sama dengan saat training
```

Semua perintah dijalankan dari folder `model/`:

```bash
python main.py tes                          # unit test
python main.py prediksi daun.jpg            # klasifikasi foto dari terminal
python main.py api-citra                    # API di http://127.0.0.1:5002
```

## Rincian

- Kode: `model/klasifikasi_citra/` (`ekstrak_fitur()`, `muat_model()`, `prediksi()`).
- Model: `model/klasifikasi_citra/model_tersimpan/rf_daun_kopi.joblib`, dilatih di
  [`model/notebook/klasifikasi_daun_kopi_rf_otomatis.ipynb`](model/notebook/klasifikasi_daun_kopi_rf_otomatis.ipynb) (Google Colab).
- `fitur.py` disalin dari notebook tanpa mengubah logika; `tests/test_citra_fitur.py` memastikan hasilnya identik.

### Menjalankan API

Butuh **Python 3.12** (sama dengan Colab; scikit-learn 1.6.1 belum mendukung Python 3.13+):

```bash
cd model
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python main.py api-citra                    # http://127.0.0.1:5002
KLASIFIKASI_TOKEN=rahasia .venv/bin/python main.py api-citra   # wajibkan header X-API-Key
.venv/bin/gunicorn -b 127.0.0.1:5002 antarmuka.api_citra:app   # produksi
```

| Endpoint | Isi |
|---|---|
| `GET /kesehatan` | `{"status": "ok", "model_dimuat": true}` (tanpa token) |
| `GET /kelas` | `[{"kode": "Cerscospora", "nama": "Cercospora (bercak daun)"}, ...]` |
| `POST /prediksi` | multipart, field `gambar` (JPEG/PNG, maksimal 5 MB) |

```bash
curl -F gambar=@daun.jpg -H "X-API-Key: rahasia" http://127.0.0.1:5002/prediksi
```

```json
{
  "prediksi": {"kode": "Leaf_rust", "nama": "Karat daun", "probabilitas": 0.639},
  "yakin": true,
  "ambang_yakin": 0.6,
  "peringkat": [
    {"kode": "Leaf_rust", "nama": "Karat daun", "probabilitas": 0.639},
    {"kode": "Miner", "nama": "Penggorok daun", "probabilitas": 0.187},
    ...
  ]
}
```

`yakin` bernilai `false` kalau probabilitas tertinggi di bawah `ambang_yakin`. Tampilkan saran
"periksa ke ahli" dalam kasus itu. Error selalu `{"status": "error", "pesan": "..."}` dengan status
400 (file tidak ada / bukan gambar), 401 (token salah), 413 (lebih dari 5 MB), atau 503 (model gagal dimuat).

### Mengganti model setelah training ulang

1. Jalankan notebook di Colab (Runtime → Run all), unduh `hasil_training.zip`.
2. Salin `rf_daun_kopi.joblib` dari zip ke `model/klasifikasi_citra/model_tersimpan/`.
3. Samakan versi di `model/requirements.txt` dengan `paket["versi_library"]` (dicetak saat model dimuat
   kalau berbeda), pasang ulang, lalu jalankan `python main.py tes` dan restart API.
4. Kalau cara ekstraksi fitur di notebook diubah, salin ulang fungsinya ke `fitur.py`; tes kesamaan fitur akan gagal sampai keduanya sama.

### Sumber data dan keterbatasan

Data: **JMuBEN dan JMuBEN2** (Jepkoech dkk., 2021, *Data in Brief* 36:107142, lisensi CC BY 4.0),
diunduh otomatis oleh notebook dari Hugging Face. Dataset gambar tidak disimpan di repo.

- Kelas Sehat hanya punya ±8 foto asli (62 gambar unik dari 8 kelompok foto), jadi hasil untuk kelas ini paling tidak bisa dipercaya.
- Model dilatih dengan **potongan area bercak**, bukan foto daun utuh. Potong foto di sekitar bercak sebelum diunggah.
- Semua data berasal dari satu kebun di Kenya; foto dari kebun, kamera, atau varietas lain bisa memberi hasil yang lebih buruk.
- Validasi silang 5 fold per kelompok (set fitur lengkap): akurasi 0,888 ± 0,028, F1 makro 0,887 ± 0,031.
  Baseline warna global saja sudah 0,857, jadi sebagian besar kemampuan model mungkin berasal dari gaya foto tiap kelas.
