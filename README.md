# Implementasi Hadoop dan Machine Learning untuk Analisis Pola serta Prediksi Jumlah Penumpang Subway NYC

https://metro-nyc-dhjed6vnywdvgk37t7qoms.streamlit.app/

## Deskripsi Proyek
Proyek ini menganalisis pola jumlah penumpang subway New York City berdasarkan stasiun dan waktu menggunakan data historis MTA. Hadoop dan Apache Spark digunakan untuk pengolahan data, sedangkan Machine Learning digunakan untuk membangun model prediksi jumlah penumpang.

## Tujuan
1. Mengidentifikasi pola jumlah penumpang berdasarkan jam, hari, bulan, dan stasiun.
2. Mengolah dan membersihkan data menggunakan Hadoop dan Apache Spark.
3. Membangun model prediksi jumlah penumpang.
4. Mengevaluasi performa model menggunakan metrik regresi.
5. Menyajikan hasil analisis melalui dashboard interaktif.

## Teknologi
- Python
- Hadoop HDFS
- Apache Spark
- Pandas
- Streamlit
- Plotly
- Machine Learning

## Struktur Proyek
- `app.py`: aplikasi dashboard Streamlit.
- `scripts/`: kode untuk inspeksi, persiapan, validasi, EDA, feature engineering, dan pemodelan.
- `data/eda/`: hasil eksplorasi dan visualisasi data.
- `data/model/`: hasil evaluasi dan prediksi model.
- `requirements.txt`: daftar dependensi aplikasi.

## Dataset
Dataset menggunakan data historis NYC Subway Hourly Ridership yang diperoleh melalui repositori UCTB. Data mencakup 426 station complexes dengan periode Februari 2022 hingga Desember 2023. Data Desember 2023 tidak mencakup satu bulan penuh.

## Menjalankan Dashboard
1. Instal dependensi:
   `pip install -r requirements.txt`
2. Jalankan aplikasi:
   `streamlit run app.py`

## Catatan
Dashboard menggunakan file hasil analisis yang tersedia di folder `data/eda/` dan `data/model/`. Hadoop dan Spark digunakan pada tahap pengolahan data, bukan sebagai persyaratan untuk menjalankan dashboard.
