# Cara Kerja Model Klasifikasi Penyakit Daun Kopi

Dokumen ini menjelaskan alur kerja folder `model/`: bagaimana model dilatih, bagaimana satu foto
diklasifikasikan, dan bagaimana API dipakai Laravel. Untuk cara menjalankan secara singkat, lihat
[README](../../README.md).

## 1. Gambaran umum

Pengguna mengunggah **foto daun kopi**. Sistem menghitung 84 angka (fitur) yang menggambarkan warna,
tekstur, dan bentuk bercak di foto itu, lalu model **Random Forest** menebak kelasnya beserta
probabilitas tiap kelas.

| Kode kelas | Nama tampilan |
|---|---|
| `Cerscospora` | Cercospora (bercak daun) |
| `Healthy` | Sehat |
| `Leaf_rust` | Karat daun |
| `Miner` | Penggorok daun |
| `Phoma` | Phoma |

Kode `Cerscospora` memang ditulis begitu (salah ketik dari dataset aslinya). Jangan diubah, karena
model menyimpan kode ini.

Ada dua tahap yang terpisah:

```mermaid
flowchart LR
    subgraph Colab["Training (sekali, di Google Colab)"]
        A[Dataset JMuBEN<br/>Hugging Face] --> B[notebook/<br/>klasifikasi_daun_kopi_rf_otomatis.ipynb]
        B --> C[hasil_training.zip<br/>rf_daun_kopi.joblib + laporan]
    end
    subgraph Repo["Pemakaian (folder model/)"]
        D[klasifikasi_citra/model_tersimpan/<br/>rf_daun_kopi.joblib]
        E[Laravel] -- "POST /prediksi (foto)" --> F[antarmuka/api_citra.py]
        F --> G[klasifikasi_citra/prediksi.py]
        G --> H[klasifikasi_citra/fitur.py]
        G -. memuat .-> D
        F -- JSON --> E
    end
    C -- salin manual --> D
```

- **Training** hanya terjadi di notebook. Repo tidak melatih ulang model dan tidak menyimpan dataset gambar.
- **Pemakaian** hanya memuat model yang sudah jadi, lalu menghitung fitur dengan cara yang **persis sama**
  seperti saat training.

## 2. Isi folder

```
model/
├── main.py                      pintu masuk: tes | prediksi FOTO | api-citra
├── klasifikasi_citra/
│   ├── __init__.py                ekspor: muat_model, prediksi, ekstrak_fitur
│   ├── fitur.py                   ekstraksi 84 fitur (disalin dari notebook)
│   ├── prediksi.py                validasi gambar, muat model, prediksi
│   └── model_tersimpan/rf_daun_kopi.joblib
├── antarmuka/api_citra.py       API Flask untuk Laravel (port 5002)
├── notebook/                    notebook training Colab
├── tests/
│   ├── test_citra_fitur.py        fitur.py == kode notebook
│   ├── test_citra_prediksi.py     bentuk keluaran, penolakan masukan salah
│   └── test_citra_api.py          status HTTP dan bentuk JSON
├── docs/cara_kerja.md           dokumen ini
└── requirements.txt             versi library dipin
```

Arah ketergantungan: `main.py` dan `antarmuka/` memakai `klasifikasi_citra/`. `klasifikasi_citra/` tidak
memakai folder lain, jadi bisa dipakai dari kode Python lain apa adanya.

## 3. Workflow training (notebook)

Notebook dijalankan di Google Colab dengan **Runtime → Run all**. Urutan selnya:

| Sel | Langkah | Penjelasan |
|---|---|---|
| 1 | Konfigurasi | `UKURAN = 128`, `AMBANG_YAKIN = 0.60`, `SEED = 42`, `AMBANG_HASH = 6`, nama kelas |
| 2 | Pasang library | scikit-image, huggingface_hub, pyarrow |
| 3 | Unduh dataset | File parquet dari Hugging Face. Setiap gambar disimpan dengan nama = md5 isinya, jadi duplikat persis hanya tersimpan sekali |
| 4 | Buang duplikat & kelompokkan | Gambar identik di dua kelas dibuang. Gambar sekelas yang *average hash*-nya berbeda ≤ 6 bit digabung ke satu **kelompok foto** |
| 5 | Bagi train/test | `StratifiedGroupKFold` 5 bagian: 20% kelompok untuk test, dan test hanya memakai 1 gambar per kelompok |
| 6 | Ekstraksi fitur | Tiga set fitur: `baseline_warna_global` (12), `tekstur_bentuk` (44), `lengkap` (84) |
| 7 | Latih Random Forest | `RandomizedSearchCV` 20 kombinasi, validasi silang per kelompok, skor F1 makro |
| 7b | Kestabilan | Validasi silang 5 fold per kelompok pada semua data |
| 8 | Evaluasi | Classification report, confusion matrix, feature importance, contoh prediksi salah |
| 9 | Simpan model | `paket` disimpan ke `rf_daun_kopi.joblib` |
| 10 | Coba prediksi | Unggah foto dan lihat hasilnya |
| 11 | Unduh hasil | `hasil_training.zip` |

### Kenapa dibagi per kelompok foto?

Dataset aslinya berisi ±58.500 gambar, tetapi sebagian besar adalah salinan atau variasi kecil
(kecerahan, sedikit geser) dari foto yang sama. Kalau satu foto muncul di train **dan** di test,
akurasi terlihat tinggi padahal model hanya "hafal". Karena itu pembagian dilakukan per kelompok foto.

| Kelas | Baris asli | Gambar unik | Kelompok foto |
|---|---:|---:|---:|
| Cercospora | 7.681 | 322 | 50 |
| Sehat | 18.983 | 62 | 8 |
| Karat daun | 8.336 | 1.042 | 183 |
| Penggorok daun | 16.978 | 1.639 | 200 |
| Phoma | 6.571 | 691 | 128 |

### Isi file model (`paket`)

`rf_daun_kopi.joblib` berisi sebuah dict:

| Kunci | Isi |
|---|---|
| `model` | `RandomForestClassifier` (84 fitur) |
| `kelas` | kode kelas, urutan sama dengan `model.classes_` |
| `nama_kelas` | kode → nama tampilan |
| `ukuran` | 128 (gambar diubah ke 128 × 128) |
| `ambang_yakin` | 0,6 |
| `set_fitur` | `"lengkap"` |
| `catatan` | ringkasan fitur dan sumber data |
| `versi_library` | versi scikit-learn, numpy, dll. saat training. Baru ada untuk training **setelah** notebook di repo ini; model yang sekarang belum punya |

Parameter model terbaik: `n_estimators=200`, `max_depth=10`, `min_samples_leaf=2`,
`max_features="sqrt"`, `class_weight="balanced_subsample"`.

## 4. Cara kerja satu prediksi

```mermaid
flowchart TD
    A[bytes file] --> B{JPEG/PNG valid?<br/>≤ 40 juta piksel?}
    B -- tidak --> X[ValueError<br/>pesan Indonesia]
    B -- ya --> C[Putar sesuai EXIF]
    C --> D[RGB, resize 128×128 bilinear, /255]
    D --> E[Gray-world white balance]
    E --> F1[Fitur warna<br/>40 angka]
    E --> G[Abu-abu<br/>0,299R + 0,587G + 0,114B]
    G --> F2[Fitur tekstur<br/>38 angka]
    E --> F3[Fitur bentuk bercak<br/>6 angka]
    F1 & F2 & F3 --> H[gabung: 84 angka]
    H --> I[Random Forest<br/>predict_proba]
    I --> J[urutkan probabilitas<br/>yakin = tertinggi ≥ 0,6]
```

### 4.1 Validasi gambar (`prediksi.buka_gambar`)

1. Data kosong → ditolak.
2. Dibuka dengan Pillow lalu dicek dengan `verify()`. File rusak atau bukan gambar → ditolak.
3. Hanya format **JPEG** dan **PNG** yang diterima (GIF, BMP, WebP ditolak).
4. Lebih dari **40 juta piksel** → ditolak, supaya file kecil yang "meledak" saat dibuka tidak menghabiskan memori.
5. `ImageOps.exif_transpose` memutar foto HP sesuai tag EXIF supaya tidak miring atau terbalik.

Semua penolakan berupa `ValueError` dengan pesan berbahasa Indonesia. API mengubahnya menjadi status 400.

### 4.2 Praproses (`fitur.muat_rgb`, `fitur.gray_world`)

- Gambar diubah ke RGB, diperkecil ke 128 × 128 (bilinear), lalu nilainya dibagi 255 (rentang 0..1).
- **Gray-world white balance**: rata-rata tiap kanal warna disamakan. Tujuannya mengurangi perbedaan
  kamera dan pencahayaan, supaya model belajar warna bercak, bukan warna lampu atau kamera.

### 4.3 Fitur (84 angka)

| Kelompok | Fungsi | Jumlah | Isi |
|---|---|---:|---|
| Warna | `fitur_warna` | 40 | Histogram HSV (H 16 bin, S 8, V 8) + persentil 10/50/90 dan simpangan baku kanal a\* dan b\* dari ruang warna Lab |
| Tekstur | `fitur_tekstur` | 38 | LBP R=1 (10 bin) + LBP R=2 (18 bin) + GLCM (contrast, dissimilarity, homogeneity, energy, correlation) pada jarak 1 dan 3 |
| Bentuk bercak | `fitur_bentuk_bercak` | 6 | Luas total bercak, jumlah bercak, jumlah bercak kecil, luas bercak terbesar, rata-rata luas, kekompakan bercak terbesar |

Istilah:
- **HSV / Lab**: cara lain menulis warna. HSV memisahkan jenis warna (hue), kepekatan, dan kecerahan.
  Di Lab, kanal a\* tinggi berarti kemerahan/kecokelatan, rendah berarti kehijauan.
- **LBP (Local Binary Pattern)**: membandingkan tiap piksel dengan tetangganya untuk menangkap pola halus atau kasar.
- **GLCM**: menghitung seberapa sering dua tingkat keabuan muncul berdampingan. Hasilnya menggambarkan kekasaran dan keteraturan tekstur.
- **Bercak**: piksel yang kurang hijau (a\* lebih dari median + 8) atau sangat gelap (L\* < 20), lalu dibersihkan dengan *binary opening*.

Urutan gabungan **harus** `[warna, tekstur, bentuk]`, sama dengan notebook. Urutan lain membuat model
membaca angka di posisi yang salah tanpa memberi error.

Kontribusi tiap kelompok pada keputusan model (feature importance): warna 0,477, tekstur 0,454,
bentuk bercak 0,069.

### 4.4 Keputusan (`prediksi.prediksi`)

- `predict_proba` memberi probabilitas untuk 5 kelas (jumlahnya 1).
- Kelas diurutkan dari probabilitas terbesar. Yang pertama menjadi `prediksi`.
- `yakin = true` kalau probabilitas tertinggi ≥ `ambang_yakin` (0,6). Kalau `false`, tampilkan saran
  "periksa ke ahli" ke pengguna.
- Model dimuat **sekali** per proses (`functools.lru_cache`), jadi permintaan berikutnya tidak membaca file lagi.

## 5. API untuk Laravel (`antarmuka/api_citra.py`)

```mermaid
sequenceDiagram
    participant L as Laravel
    participant A as API Flask (5002)
    participant P as klasifikasi_citra
    L->>A: POST /prediksi (multipart, field "gambar", X-API-Key)
    A->>A: cek token (401), ukuran ≤ 5 MB (413), field ada (400)
    A->>P: muat_model() (sekali; gagal → 503)
    A->>P: prediksi(bytes)
    P-->>A: hasil atau ValueError (→ 400)
    A-->>L: 200 JSON
```

| Endpoint | Token | Keterangan |
|---|---|---|
| `GET /kesehatan` | tidak | `{"status": "ok", "model_dimuat": true}`. Untuk monitoring |
| `GET /kelas` | ya* | daftar `{"kode", "nama"}` |
| `POST /prediksi` | ya* | multipart, field `gambar`, JPEG/PNG maksimal 5 MB |

\* Token hanya diperiksa kalau variabel lingkungan `KLASIFIKASI_TOKEN` diisi. Header yang dicek: `X-API-Key`.

Contoh respons `POST /prediksi`:

```json
{
  "prediksi": {"kode": "Leaf_rust", "nama": "Karat daun", "probabilitas": 0.639},
  "yakin": true,
  "ambang_yakin": 0.6,
  "peringkat": [
    {"kode": "Leaf_rust", "nama": "Karat daun", "probabilitas": 0.639},
    {"kode": "Miner", "nama": "Penggorok daun", "probabilitas": 0.187},
    {"kode": "Phoma", "nama": "Phoma", "probabilitas": 0.091},
    {"kode": "Cerscospora", "nama": "Cercospora (bercak daun)", "probabilitas": 0.048},
    {"kode": "Healthy", "nama": "Sehat", "probabilitas": 0.035}
  ]
}
```

Semua error berbentuk `{"status": "error", "pesan": "..."}`:

| Status | Kapan |
|---|---|
| 400 | field `gambar` tidak ada, atau file bukan JPEG/PNG yang valid |
| 401 | token wajib tetapi header `X-API-Key` tidak ada atau salah |
| 404 / 405 | endpoint atau metode HTTP salah |
| 413 | file lebih dari 5 MB |
| 503 | file model tidak ada atau gagal dimuat (detail di log server) |
| 500 | error lain (detail di log server, tidak dikirim ke klien) |

Contoh pemanggilan dari Laravel:

```php
$respons = Http::withHeaders(['X-API-Key' => env('KLASIFIKASI_TOKEN')])
    ->attach('gambar', file_get_contents($request->file('foto')->getRealPath()), 'daun.jpg')
    ->post('http://127.0.0.1:5002/prediksi');
```

## 6. Menjalankan

Butuh **Python 3.12**. scikit-learn 1.6.1, versi yang dipakai saat training, tidak bisa dipasang di Python 3.13 ke atas.

```bash
cd model
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python main.py tes                     # unit test
.venv/bin/python main.py prediksi daun.jpg       # klasifikasi foto dari terminal
.venv/bin/python main.py api-citra               # API di http://127.0.0.1:5002
KLASIFIKASI_TOKEN=rahasia .venv/bin/python main.py api-citra
.venv/bin/gunicorn -b 127.0.0.1:5002 antarmuka.api_citra:app   # produksi
```

## 7. Pengujian

| File | Yang dijamin |
|---|---|
| `test_citra_fitur.py` | Fungsi ekstraksi diambil langsung dari `.ipynb` (hanya definisi fungsinya), lalu dibandingkan dengan `fitur.py` pada 16 gambar sintetis (PNG dan JPEG). Harus sama sampai 1e-6 |
| `test_citra_prediksi.py` | Bentuk keluaran, probabilitas berjumlah 1 dan terurut, kelas sesuai paket, model dimuat sekali, masukan bukan gambar / GIF / terpotong / terlalu besar ditolak |
| `test_citra_api.py` | 200 untuk gambar valid; 400 tanpa file atau file teks; 401 token salah; 413 file besar; 503 model gagal dimuat; 404/405 |

Tes prediksi dan API dilewati (skip) kalau file model belum ada.

## 8. Mengganti model setelah training ulang

1. Jalankan notebook di Colab, unduh `hasil_training.zip`.
2. Salin `rf_daun_kopi.joblib` ke `model/klasifikasi_citra/model_tersimpan/`.
3. Samakan versi di `requirements.txt` dengan `paket["versi_library"]`. Kalau berbeda, `muat_model()`
   menampilkan peringatan yang menyebut library mana yang berbeda.
4. Jalankan `python main.py tes`, lalu restart API (model hanya dimuat sekali per proses).
5. Kalau cara ekstraksi fitur di notebook diubah, salin ulang fungsinya ke `fitur.py`. Tes kesamaan
   fitur akan gagal sampai keduanya sama.

## 9. Hasil training

Model utama memakai set fitur `lengkap`.

**Data uji** (113 gambar, 1 per kelompok foto, tidak pernah dilihat saat training):

| Set fitur | Jumlah fitur | Akurasi | Balanced accuracy | F1 makro |
|---|---:|---:|---:|---:|
| baseline warna global | 12 | 0,867 | 0,743 | 0,781 |
| tekstur + bentuk | 44 | 0,867 | 0,746 | 0,805 |
| **lengkap** | **84** | **0,965** | **0,954** | **0,966** |

**Validasi silang 5 fold per kelompok** (lebih stabil, sebaiknya angka ini yang dilaporkan):

| Set fitur | Akurasi | F1 makro | Balanced accuracy |
|---|---|---|---|
| baseline warna global | 0,857 ± 0,044 | 0,856 ± 0,036 | 0,856 ± 0,043 |
| tekstur + bentuk | 0,846 ± 0,061 | 0,770 ± 0,124 | 0,753 ± 0,134 |
| **lengkap** | **0,888 ± 0,028** | **0,887 ± 0,031** | **0,886 ± 0,039** |

Cara membacanya: baseline yang hanya memakai rata-rata warna foto mentah sudah mencapai 0,857. Artinya
sebagian kemampuan model mungkin berasal dari "gaya foto" tiap kelas (kamera, pencahayaan), bukan dari
ciri penyakitnya. Selisih `lengkap` di atas baseline (±0,03) adalah gambaran yang lebih jujur tentang
manfaat fitur penyakit.

## 10. Sumber data dan keterbatasan

Data: **JMuBEN dan JMuBEN2** (Jepkoech dkk., 2021, *Data in Brief* 36:107142, lisensi CC BY 4.0),
dari Hugging Face `Project-AgML/arabica_coffee_leaf_disease_classification`.

- **Kelas Sehat sangat sedikit:** hanya ±8 foto asli (62 gambar unik dalam 8 kelompok), dan data ujinya hanya 2 gambar. Hasil untuk kelas ini paling tidak bisa dipercaya.
- **Potongan bercak, bukan daun utuh:** model dilatih dengan potongan kecil area bercak. Foto daun utuh atau foto dengan banyak latar belakang bisa salah. Sarankan pengguna memotong (crop) foto di sekitar bercak.
- **Satu kebun di Kenya:** semua data berasal dari sana. Foto dari kebun, kamera, atau varietas lain bisa memberi hasil yang lebih buruk.
- **Hanya 5 kelas:** penyakit lain tetap akan ditebak sebagai salah satu dari 5 kelas ini. Kolom `yakin` membantu, tetapi tidak menjamin.
- **Versi library:** hanya scikit-learn 1.6.1 yang pasti (terbaca dari file model). Versi library lain di `requirements.txt` adalah perkiraan versi Colab.
