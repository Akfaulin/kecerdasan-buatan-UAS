"""Structured agronomic metadata for the four rice leaf classification classes."""

from typing import Any

DISEASE_CATALOG: dict[str, dict[str, Any]] = {
    "Bacterial Leaf Blight": {
        "class_name": "Bacterial Leaf Blight",
        "label_id": "Hawar Daun Bakteri",
        "short_tag": "Infeksi Bakteri",
        "severity": "disease",
        "pathogen": "Bakteri Xanthomonas oryzae pv. oryzae",
        "summary": (
            "Penyakit hawar daun bakteri yang sering muncul pada musim hujan atau "
            "lahan dengan kelembapan tinggi dan pemupukan nitrogen berlebih."
        ),
        "symptoms": [
            "Garis basah berwarna kuning kehijauan muncul dari tepi atau ujung helai daun.",
            "Bercak memanjang mengikuti tulang daun lalu mengering menjadi kuning pucat atau abu-abu.",
            "Pada pagi hari lembap, permukaan bercak muda terkadang mengeluarkan cairan bakteri kekuningan.",
        ],
        "actions": [
            "Kurangi pemupukan nitrogen berlebih dan seimbangkan dengan kalium (K) agar jaringan daun lebih kuat.",
            "Atur pengairan secara berselang (intermittent) dan hindari genangan air terlalu dalam.",
            "Bersihkan gulma inang di sekitar pematang dan jaga sanitasi alat panen agar bakteri tidak menyebar.",
        ],
        "sample_file": "sample_bacterial_leaf_blight.jpg",
        "sample_dimensions": (1170, 1560),
    },
    "Brown Spot": {
        "class_name": "Brown Spot",
        "label_id": "Bercak Cokelat",
        "short_tag": "Infeksi Jamur",
        "severity": "disease",
        "pathogen": "Jamur Bipolaris oryzae (Cochliobolus miyabeanus)",
        "summary": (
            "Penyakit jamur yang kerap berkaitan dengan lahan kurang subur, "
            "kekurangan kalium atau silika, serta stres kekeringan."
        ),
        "symptoms": [
            "Bercak kecil berbentuk bulat hingga oval berwarna cokelat tua tersebar di permukaan daun.",
            "Bagian tengah bercak yang lebih tua sering tampak pucat keabu-abuan dengan tepi cokelat atau kuning.",
            "Pada serangan berat, bercak menyatu sehingga ujung daun mengering lebih cepat.",
        ],
        "actions": [
            "Perbaiki kesuburan tanah dengan pemupukan berimbang, terutama unsur kalium dan bahan organik.",
            "Gunakan benih sehat atau lakukan perlakuan benih sebelum tanam pada musim berikutnya.",
            "Jaga kecukupan air sawah agar tanaman tidak mengalami stres kekeringan berkepanjangan.",
        ],
        "sample_file": "sample_brown_spot.jpg",
        "sample_dimensions": (1080, 1661),
    },
    "Healthy Leaf": {
        "class_name": "Healthy Leaf",
        "label_id": "Daun Padi Sehat",
        "short_tag": "Kondisi Normal",
        "severity": "healthy",
        "pathogen": "Tidak terdeteksi gejala penyakit utama",
        "summary": (
            "Helai daun tampak hijau merata tanpa bercak nekrotik, garis hawar, "
            "atau penguningan khas virus."
        ),
        "symptoms": [
            "Warna helai daun hijau seragam dari pangkal hingga ujung daun.",
            "Permukaan daun utuh tanpa bercak cokelat oval maupun tepi daun yang mengering tidak normal.",
            "Pertumbuhan daun tegak dan tidak menunjukkan gejala kerdil atau belang kuning jingga.",
        ],
        "actions": [
            "Pertahankan jadwal pemupukan berimbang dan pengaturan pengairan yang konsisten.",
            "Lakukan pengamatan rutin di beberapa titik petak sawah setiap pekan untuk deteksi dini.",
            "Jaga kebersihan pematang dari gulma agar populasi serangga vektor tetap rendah.",
        ],
        "sample_file": "sample_healthy_leaf.jpg",
        "sample_dimensions": (1600, 1200),
    },
    "Tungro Virus": {
        "class_name": "Tungro Virus",
        "label_id": "Virus Tungro",
        "short_tag": "Infeksi Virus",
        "severity": "disease",
        "pathogen": "Rice Tungro Bacilliform Virus (RTBV) & Spherical Virus (RTSV) via wereng hijau",
        "summary": (
            "Penyakit virus yang ditularkan oleh serangga vektor wereng hijau "
            "(Nephotettix virescens) dan dapat menghambat pertumbuhan rumpun padi."
        ),
        "symptoms": [
            "Daun berubah warna menjadi kuning hingga kuning jingga mulai dari ujung daun ke arah pangkal.",
            "Jumlah anakan berkurang dan tinggi tanaman tampak lebih kerdil dibanding rumpun sehat.",
            "Gejala sering muncul mengelompok di area tertentu mengikuti penyebaran wereng hijau.",
        ],
        "actions": [
            "Kendalikan populasi wereng hijau segera di sekitar petak terserang agar penularan berhenti.",
            "Cabut dan musnahkan rumpun yang terinfeksi berat pada fase vegetatif awal untuk memutus sumber inokulum.",
            "Terapkan tanam serempak dan pertimbangkan varietas tahan tungro pada musim tanam berikutnya.",
        ],
        "sample_file": "sample_tungro_virus.jpg",
        "sample_dimensions": (1200, 1600),
    },
}

CLASS_ORDER: list[str] = [
    "Bacterial Leaf Blight",
    "Brown Spot",
    "Healthy Leaf",
    "Tungro Virus",
]

FIELD_DISCLAIMER = (
    "Hasil klasifikasi dan langkah awal ini merupakan alat bantu identifikasi awal. "
    "Untuk keputusan penggunaan pestisida atau penanganan skala luas, konsultasikan dengan "
    "penyuluh pertanian setempat."
)
