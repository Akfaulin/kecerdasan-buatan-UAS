# Klasifikasi Penyakit Daun Padi Menggunakan CNN pada Aplikasi Web Berbasis Flask

Aplikasi web berbasis Flask untuk mengklasifikasikan 4 kelas kondisi daun padi menggunakan model Convolutional Neural Network (CNN) Transfer Learning `EfficientNetV2B0` yang diekspor ke format TFLite (`model_padi.tflite`) dan dijalankan secara lokal melalui LiteRT (`ai-edge-litert`).

## Kelas Target

1. `Bacterial Leaf Blight` (Hawar Daun Bakteri)
2. `Brown Spot` (Bercak Cokelat)
3. `Healthy Leaf` (Daun Padi Sehat)
4. `Tungro Virus` (Virus Tungro)

## Ringkasan Model & Dataset

Seluruh metrik berikut berasal dari berkas `model/training_report.json` hasil pelatihan pada notebook `model/UAS_Klasifikasi_Penyakit_Daun_Padi_CNN.ipynb`:

- **Arsitektur**: EfficientNetV2B0 (Transfer Learning, 1-Stage)
- **Dataset**: [RiceLeafBD (Mendeley Data DOI 10.17632/kx9rx8p2mz.1)](https://doi.org/10.17632/kx9rx8p2mz.1) | [Paper arXiv:2501.08912](https://arxiv.org/abs/2501.08912)
- **Jumlah Citra Bersih**: 1.422 gambar (Training: 995, Validation: 213, Testing: 214)
- **Test Accuracy**: 93,93% (`0.9393`)
- **Macro Precision**: 94,32% (`0.9432`)
- **Macro Recall**: 94,67% (`0.9467`)
- **Macro F1-Score**: 94,46% (`0.9446`)
- **Macro ROC-AUC**: `0.9941`
- **Test Loss**: `0.1534`
- **Status Pelatihan**: GOOD FIT (best epoch ke-6 dari 11 epoch)

## Fitur Aplikasi Web

- **Unggah Foto (Drag & Drop atau File Picker)**: mendukung format JPG, PNG, dan WEBP hingga 10 MB, lengkap dengan perbaikan orientasi EXIF otomatis.
- **Inferensi Lokal Cepat**: memproses citra identik dengan notebook pelatihan (RGB, resize 224x224 `INTER_AREA`, rentang piksel `[0, 255]` karena normalisasi tertanam pada `EfficientNetV2B0`) dengan waktu inferensi puluhan milidetik di CPU.
- **Peringatan Ambang Keyakinan (65%)**: memberi peringatan bila probabilitas prediksi berada di bawah 65% agar pengguna mengambil foto lebih jelas.
- **Distribusi Probabilitas & Panduan Awal**: menampilkan probabilitas ke-4 kelas beserta ringkasan ciri visual dan langkah penanganan awal.
- **Riwayat Pemeriksaan Sesi**: mencatat hasil klasifikasi sementara di browser (`localStorage`) agar mudah dibandingkan saat demo.
- **Tab Evaluasi Model & Panduan Kelas**: menyajikan tabel matriks konfusi 4x4 dan 11 grafik evaluasi/EDA asli hasil pelatihan.

## Inovasi, Keterbatasan, & Rencana Pengembangan

- **Permasalahan yang Diselesaikan**: identifikasi penyakit daun padi di lapangan sering tertukar karena kemiripan gejala visual (khususnya antara Hawar Daun Bakteri dan Virus Tungro yang sama-sama menguningkan helai daun, padahal penyebab dan penanganannya berbeda).
- **Inovasi & Pembeda**:
  1. Audit pembersihan dataset (1.560 mentah menjadi 1.422 citra bersih, nol duplikat MD5, perbaikan 225 orientasi EXIF Tungro) dan peningkatan resolusi input ke `224x224` sehingga akurasi uji meningkat dari 91,5% pada paper referensi menjadi 93,93%.
  2. Inferensi lokal ringan menggunakan `model_padi.tflite` melalui LiteRT (`ai-edge-litert`) dengan akurasi identik versi Keras (selisih `0,000000`) tanpa membutuhkan GPU atau layanan cloud berbayar.
  3. Mekanisme ambang keyakinan (`65%`) untuk memperingatkan pengguna jika gambar buram atau bukan daun padi, dipadukan dengan panduan gejala awal dan transparansi metrik evaluasi riil.
- **Keterbatasan**: baru mengenali 4 kelas daun padi, masih terdapat 10 kesalahan tumpang tindih antara *Tungro Virus* dan *Bacterial Leaf Blight* dari 214 data uji, serta baru berupa klasifikasi 1 label per gambar.
- **Rencana Pengembangan**: menambah kelas penyakit padi lain (seperti *Leaf Blast* dan *Sheath Blight*) dengan data lapangan lokal Indonesia, menambahkan visualisasi Grad-CAM untuk menyoroti area bercak daun, serta perluasan ke aplikasi seluler offline.

## Struktur Direktori

```text
.
├── app.py                  # Server Flask dan endpoint API
├── inference.py            # Modul praproses dan inferensi LiteRT (TFLite)
├── disease_info.py         # Data ciri visual dan panduan awal 4 kelas
├── requirements.txt        # Daftar dependensi Python
├── model/
│   ├── model_padi.tflite   # Model CNN terlatih (Float32 TFLite)
│   ├── labels.txt          # Urutan resmi nama kelas
│   ├── training_report.json
│   └── UAS_Klasifikasi_Penyakit_Daun_Padi_CNN.ipynb
├── templates/
│   └── index.html          # Antarmuka web Jinja2
└── static/
    ├── css/style.css
    ├── js/app.js
    ├── eval/               # Grafik evaluasi asli dari pelatihan
    └── samples/            # 4 foto sampel murni partisi Testing 15% RiceLeafBD
```

## Cara Menjalankan di Komputer Lokal (Windows PowerShell)

1. Aktifkan virtual environment yang sudah disiapkan (atau buat baru bila di komputer lain):

```powershell
# Jika di komputer baru:
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

2. Jalankan server Flask:

```powershell
.\.venv\Scripts\python.exe app.py
```

3. Buka browser dan akses:

```text
http://127.0.0.1:5000
```

## Deploy Online Gratis di PythonAnywhere (Tanpa Kartu Kredit)

Repository ini menyediakan `requirements-pythonanywhere.txt` yang ringan (tanpa OpenCV, memakai `Pillow BOX` yang setara `INTER_AREA`) agar aman di kuota gratis 512 MB PythonAnywhere:

1. Buat akun gratis (**Beginner**) di https://www.pythonanywhere.com dan buka **Consoles > Bash**:

```bash
git clone --depth 1 https://github.com/Akfaulin/kecerdasan-buatan-UAS.git
cd kecerdasan-buatan-UAS
python3.12 -m venv venv
source venv/bin/activate
pip install --no-cache-dir -r requirements-pythonanywhere.txt
```

2. Buka tab **Web > Add a new web app > Manual configuration > Python 3.12**.
3. Pada bagian **Virtualenv**, isi: `/home/<username>/kecerdasan-buatan-UAS/venv`.
4. Pada **WSGI configuration file**, ganti isinya menjadi:

```python
import sys
path = '/home/<username>/kecerdasan-buatan-UAS'
if path not in sys.path:
    sys.path.insert(0, path)

from app import app as application
```

5. Pada bagian **Static files**, tambahkan URL `/static/` mengarah ke `/home/<username>/kecerdasan-buatan-UAS/static`, lalu klik **Reload**.

*(Alternatif lain: `Dockerfile` dan `render.yaml` juga tersedia jika ingin deploy ke Hugging Face Spaces atau Render.)*

## Endpoint API

- `GET /` : Halaman utama aplikasi web.
- `GET /api/health` : Cek status server dan daftar kelas model.
- `GET /api/report` : Mengembalikan isi `training_report.json`.
- `POST /api/predict` : Menerima `multipart/form-data` field `image` dan mengembalikan hasil prediksi JSON.
- `POST /api/predict-sample/<slug>` : Menguji salah satu dari 4 foto contoh RiceLeafBD (`bacterial_leaf_blight`, `brown_spot`, `healthy_leaf`, `tungro_virus`).
