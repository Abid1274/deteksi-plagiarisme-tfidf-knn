# BUKU PANDUAN PENGGUNA (MANUAL BOOK)
## Sistem Deteksi Kemiripan Dokumen untuk Identifikasi Plagiarisme Menggunakan TF-IDF dan Algoritma K-Nearest Neighbor

Disusun oleh: Abid Muhammad Edsa  
Repository GitHub: https://github.com/Abid1274/deteksi-plagiarisme-tfidf-knn

---

## DAFTAR ISI
1. BAB 1: Pendahuluan
2. BAB 2: Kebutuhan Sistem
3. BAB 3: Struktur Proyek
4. BAB 4: Panduan Instalasi dan Menjalankan Aplikasi
5. BAB 5: Panduan Penggunaan Fitur Aplikasi
6. BAB 6: Penjelasan Hasil Analisis
7. BAB 7: Penanganan Masalah (Troubleshooting)

---

## BAB 1: Pendahuluan

### 1.1 Deskripsi Aplikasi
Sistem Deteksi Kemiripan Dokumen adalah aplikasi berbasis web yang dikembangkan menggunakan bahasa pemrograman Python dan framework Streamlit. Aplikasi ini dirancang untuk mengukur tingkat kemiripan teks antara satu dokumen uji (target) dengan kumpulan dokumen pembanding (dataset) guna membantu mengidentifikasi potensi plagiarisme.

### 1.2 Metode yang Digunakan
1. Text Preprocessing:
   - Case Folding (mengubah seluruh teks menjadi huruf kecil).
   - Pembersihan karakter non-alfabet/angka dan normalisasi spasi.
2. Pembobotan TF-IDF (Term Frequency - Inverse Document Frequency):
   - Menghitung bobot kepentingan setiap kata dalam dokumen dibandingkan dengan seluruh koleksi dokumen.
3. Algoritma K-Nearest Neighbor (KNN) & Cosine Similarity:
   - Mengukur jarak kemiripan sudut (Cosine Distance) antara vektor dokumen uji dan dokumen pembanding, lalu mengurutkan peringkat dokumen yang paling mirip (tetangga terdekat).

---

## BAB 2: Kebutuhan Sistem

### 2.1 Perangkat Keras (Minimum)
- Prosesor: Intel Core i3 / AMD Ryzen 3 atau setara.
- RAM: 4 GB (disarankan 8 GB).
- Penyimpanan: Minimal 500 MB ruang kosong.

### 2.2 Perangkat Lunak
- Sistem Operasi: Windows 10 / 11, Linux, atau macOS.
- Python: Versi 3.10 atau lebih baru.
- Code Editor: Visual Studio Code.
- Web Browser: Google Chrome, Microsoft Edge, atau Mozilla Firefox.
- Git: Untuk mengunduh (clone) atau mendorong (push) repository GitHub.

### 2.3 Dependensi Library Python (requirements.txt)
- streamlit: Antarmuka aplikasi web interaktif.
- scikit-learn: Implementasi TF-IDF Vectorizer dan algoritma KNN (NearestNeighbors).
- pandas: Pengolahan dan penyajian data dalam bentuk tabel.
- plotly: Visualisasi grafik batang interaktif.
- pypdf: Ekstraksi teks dari dokumen berformat .pdf.
- python-docx: Ekstraksi teks dari dokumen berformat .docx.

---

## BAB 3: Struktur Proyek

deteksi_plagiarisme/
|-- app.py               # Kode utama aplikasi web Streamlit
|-- requirements.txt     # Daftar library Python yang dibutuhkan
|-- README.md            # Ringkasan dokumentasi repository
|-- MANUAL_BOOK.md       # Buku panduan pengguna lengkap
|-- .gitignore           # Daftar file/folder yang diabaikan Git
`-- dataset/             # Folder kumpulan dokumen pembanding (.txt, .pdf, .docx)
    |-- orig_taska.txt
    |-- orig_taskb.txt
    |-- orig_taskc.txt
    |-- orig_taskd.txt
    `-- orig_taske.txt

---

## BAB 4: Panduan Instalasi dan Menjalankan Aplikasi

### 4.1 Mengunduh Proyek (Clone Repository)
Buka terminal (PowerShell / Command Prompt / Git Bash) lalu jalankan:
git clone https://github.com/Abid1274/deteksi-plagiarisme-tfidf-knn.git
cd deteksi-plagiarisme-tfidf-knn

(Jika Anda sudah memiliki folder proyek D:\deteksi_plagiarisme, cukup buka folder tersebut di Visual Studio Code).

### 4.2 Menginstal Dependensi
Buka terminal di Visual Studio Code (Ctrl + ~), lalu jalankan perintah:
pip install -r requirements.txt

### 4.3 Menjalankan Aplikasi Web
1. Pastikan dokumen referensi tersedia di dalam folder dataset/ (atau siapkan dokumen pembanding untuk diunggah manual).
2. Jalankan perintah berikut di terminal:
streamlit run app.py
3. Browser akan terbuka otomatis ke alamat:
http://localhost:8501
4. Untuk menghentikan aplikasi, klik jendela terminal lalu tekan Ctrl + C.

---

## BAB 5: Panduan Penggunaan Fitur Aplikasi

### 5.1 Pengaturan Parameter di Sidebar (Panel Kiri)
- Batas Ambang Plagiarisme (Threshold %): Geser slider pada rentang 10% hingga 100% (nilai bawaan 50%). Kategori hasil ditentukan secara otomatis:
  - >= Batas Ambang: Terindikasi Plagiarisme
  - >= Setengah Batas Ambang: Kemiripan Sedang
  - < Setengah Batas Ambang: Aman / Unik
- Gunakan Folder dataset/ Lokal: Aktifkan opsi ini agar sistem secara otomatis membaca seluruh dokumen referensi di dalam folder dataset/.

### 5.2 Mengunggah Dokumen & Menjalankan Analisis
1. Pada bagian Dokumen Uji (Target), unggah 1 file yang ingin diperiksa (mendukung format .pdf, .docx, atau .txt).
2. (Opsional) Pada bagian Dokumen Pembanding Tambahan, unggah satu atau beberapa file referensi tambahan jika diperlukan.
3. Klik tombol Jalankan Analisis Deteksi Kemiripan.
4. Tunggu beberapa saat hingga proses perhitungan selesai dan hasil tampil di layar.

---

## BAB 6: Penjelasan Hasil Analisis

Setelah proses selesai, aplikasi menampilkan 4 bagian utama:

1. Kartu Ringkasan Metrik:
   Menampilkan status akhir dokumen, persentase kemiripan tertinggi, nama dokumen tetangga terdekat (K=1), serta jumlah dokumen pembanding yang melebihi batas ambang.
2. Tabel Peringkat Tetangga Terdekat (KNN):
   Menampilkan daftar seluruh dokumen pembanding yang diurutkan dari skor kemiripan tertinggi, lengkap dengan persentase kemiripan, nilai Cosine Distance, dan label statusnya.
3. Grafik Visualisasi Kemiripan:
   Grafik batang interaktif (Plotly) yang membandingkan tingkat kemiripan dokumen uji terhadap setiap dokumen pembanding, dilengkapi garis batas ambang (threshold).
4. Kata Kunci TF-IDF & Pratinjau Teks:
   Menampilkan 10 kata kunci teratas dengan bobot TF-IDF tertinggi dari dokumen uji serta pratinjau teks hasil preprocessing.

---

## BAB 7: Penanganan Masalah (Troubleshooting)

- Perintah streamlit tidak dikenali: PATH Python belum terbaca langsung oleh terminal -> Jalankan dengan perintah python -m streamlit run app.py.
- Teks pada dokumen uji kosong / tidak terbaca: File .pdf berupa hasil scan gambar (bukan teks digital) -> Gunakan file .pdf berbasis teks, .docx, atau .txt.
- Pesan dokumen pembanding tidak ditemukan: Folder dataset/ kosong atau belum diaktifkan -> Pastikan file referensi ada di folder dataset/ atau unggah melalui kolom pembanding tambahan.
- Modul tidak ditemukan (ModuleNotFoundError): Library belum terinstal di environment Python aktif -> Jalankan ulang pip install -r requirements.txt di terminal.