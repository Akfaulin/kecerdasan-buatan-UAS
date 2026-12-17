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
- **Tab Evaluasi Model & Panduan Kelas**: menyajikan tabel matriks konfusi 4x4 dan grafik evaluasi asli hasil pelatihan.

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

## Endpoint API

- `GET /` : Halaman utama aplikasi web.
- `GET /api/health` : Cek status server dan daftar kelas model.
- `GET /api/report` : Mengembalikan isi `training_report.json`.
- `POST /api/predict` : Menerima `multipart/form-data` field `image` dan mengembalikan hasil prediksi JSON.
- `POST /api/predict-sample/<slug>` : Menguji salah satu dari 4 foto contoh RiceLeafBD (`bacterial_leaf_blight`, `brown_spot`, `healthy_leaf`, `tungro_virus`).
