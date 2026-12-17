# Sistem Deteksi Kemiripan Dokumen untuk Identifikasi Plagiarisme (TF-IDF & KNN)

Aplikasi berbasis web menggunakan **Python** dan **Streamlit** untuk mendeteksi tingkat kemiripan teks antara dokumen uji dan kumpulan dokumen pembanding (dataset) menggunakan pembobotan **TF-IDF (*Term Frequency - Inverse Document Frequency*)** dan algoritma **K-Nearest Neighbor (KNN)** dengan metrik *Cosine Similarity*.

## Fitur Utama
* **Ekstraksi Multi-Format:** Mendukung pembacaan teks dari file `.pdf`, `.docx`, dan `.txt`.
* **Text Preprocessing:** *Case folding* (huruf kecil), pembersihan karakter non-alfabet/angka, dan normalisasi spasi.
* **Pembobotan TF-IDF & Pencarian KNN:** Menghitung bobot kata, mengukur *Cosine Distance* terhadap dokumen pembanding, lalu mengurutkan peringkat kemiripan.
* **Pengaturan Batas Ambang (*Threshold*):** Menentukan batas persentase kemiripan untuk mengkategorikan hasil (*Terindikasi Plagiarisme*, *Kemiripan Sedang*, atau *Aman / Unik*).
* **Visualisasi & Analisis:** Menampilkan kartu ringkasan metrik, tabel peringkat tetangga terdekat, grafik batang interaktif (Plotly), serta 10 kata kunci dengan bobot TF-IDF tertinggi.

## Struktur Folder
```text
deteksi_plagiarisme/
├── app.py               # Kode utama aplikasi web Streamlit
├── requirements.txt     # Daftar dependensi library Python
├── README.md            # Dokumentasi proyek
├── .gitignore           # Daftar file/folder yang diabaikan Git
└── dataset/             # Folder dokumen pembanding (.txt, .pdf, .docx)