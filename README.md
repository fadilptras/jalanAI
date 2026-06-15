# JalanAI: Sistem Prediksi dan Optimasi Infrastruktur Jalan

JalanAI adalah aplikasi berbasis web yang dirancang untuk memprediksi harga material perkerasan jalan dan mengoptimalkan Rencana Anggaran Biaya (RAB) proyek. Sistem ini mengintegrasikan model pembelajaran mesin dengan algoritma optimasi untuk membantu pengambilan keputusan teknis dalam skenario anggaran terbatas.

## Deskripsi Sistem

Aplikasi ini berfokus pada pemecahan masalah efisiensi anggaran jalan melalui dua fungsi utama:

1. **Peramalan Harga Material (Machine Learning)**
   Sistem menggunakan arsitektur Jaringan Syaraf Tiruan (JST) yang dilatih menggunakan dataset historis harga material bulanan (periode 2017 hingga awal 2024). Model ini memprediksi harga satuan untuk empat lapisan utama perkerasan:
   * Lapis Pondasi Agregat (LPA)
   * Pelaburan Keras
   * Burda
   * Latasir

2. **Optimasi Anggaran (Fractional Greedy)**
   Sistem mengimplementasikan pendekatan logis algoritma *Fractional Greedy* untuk penyesuaian target fisik. Ketika pagu anggaran (budget maksimal) yang diinput tidak mencukupi untuk membangun target panjang jalan awal, sistem akan memangkas metrik panjang jalan secara proporsional. Pendekatan ini dipilih untuk memastikan 100% kualitas struktural dan ketebalan keempat lapis perkerasan tetap terjaga sesuai standar teknis, alih-alih menurunkan kualitas material.

## Teknologi Utama

* **Pemodelan & Pemrosesan Data**: Python, TensorFlow/Keras (arsitektur JST), Scikit-Learn (MinMaxScaler untuk normalisasi data), Pandas, dan Joblib.
* **Antarmuka Pengguna**: Streamlit. Antarmuka disesuaikan menggunakan CSS kustom dengan pendekatan tata letak visual yang presisi, memanfaatkan palet warna gelap dengan aksen warna solid untuk menonjolkan metrik dan visualisasi data.

## Struktur Repositori

* `app.py`: Skrip utama berisi antarmuka Streamlit, logika integrasi model JST, dan kalkulasi RAB.
* `model_jst_jalan.h5`: Model *Neural Network* yang telah dilatih dan siap melakukan inferensi.
* `scaler_harga.pkl` / `scaler_tahun.pkl`: Objek parameter skala yang dibutuhkan untuk normalisasi dan de-normalisasi *input/output* model.
* `dataset_harga_jalan_bulanan.csv`: Data mentah historis harga material jalan.
* `style.css`: Lembar gaya kustom untuk desain antarmuka aplikasi.
