from pathlib import Path
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent

# Dukung dua struktur repository:
# 1) data/eda dan data/model
# 2) eda dan model langsung di root repository
def find_data_dir(folder_name):
    candidates = [
        BASE / "data" / folder_name,
        BASE / folder_name,
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    # Kembalikan lokasi standar agar pesan file yang hilang tetap jelas.
    return candidates[0]

EDA = find_data_dir("eda")
MODEL = find_data_dir("model")

st.set_page_config(
    page_title="Metro NYC Analytics",
    page_icon="🚇",
    layout="wide"
)

st.title("🚇 Metro NYC Analytics")
st.caption(
    "AI & Business Intelligence | Analisis Pola dan Prediksi "
    "Ridership MTA New York City"
)

# =====================================================
# FUNGSI LOAD DATA
# =====================================================

@st.cache_data
def load_csv(path):
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()

@st.cache_data
def load_json(path):
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return None

hourly = load_csv(EDA / "hourly_pattern.csv")
weekly = load_csv(EDA / "weekday_weekend_pattern.csv")
stations = load_csv(EDA / "top_10_stations.csv")
monthly = load_csv(EDA / "monthly_pattern.csv")
quality = load_json(EDA / "data_quality.json")

metrics = load_json(MODEL / "model_metrics.json")
comparison = load_csv(MODEL / "model_comparison.csv")
importance = load_csv(MODEL / "feature_importance.csv")
predictions = load_csv(MODEL / "prediction_sample.csv")
split_month = load_csv(MODEL / "train_test_by_month.csv")

# Diagnostik lokasi dan file: membantu menemukan file yang belum ter-upload ke GitHub.
with st.sidebar.expander("Diagnostik file aplikasi"):
    st.caption(f"Folder EDA: {EDA.relative_to(BASE) if EDA.is_relative_to(BASE) else EDA}")
    st.caption(f"Folder model: {MODEL.relative_to(BASE) if MODEL.is_relative_to(BASE) else MODEL}")
    required_files = [
        EDA / "hourly_pattern.csv",
        EDA / "weekday_weekend_pattern.csv",
        EDA / "top_10_stations.csv",
        EDA / "monthly_pattern.csv",
        EDA / "data_quality.json",
        MODEL / "model_metrics.json",
        MODEL / "model_comparison.csv",
        MODEL / "feature_importance.csv",
        MODEL / "prediction_sample.csv",
        MODEL / "train_test_by_month.csv",
    ]
    missing_files = [str(p.relative_to(BASE)) for p in required_files if not p.is_file()]
    if missing_files:
        st.error("File berikut belum ditemukan:")
        for missing in missing_files:
            st.write(f"- `{missing}`")
    else:
        st.success("Semua file data utama ditemukan.")

# =====================================================
# NAVIGASI
# =====================================================

pages = [
    "Ringkasan Dashboard",
    "1. Business Understanding",
    "2. Data Understanding",
    "3. Exploratory Data Analysis",
    "4. Data Preparation",
    "5. Modeling",
    "6. Model Evaluation",
    "7. Prediction & Simulation",
    "8. Business Recommendations",
    "9. Contribution & Reflection"
]

page = st.sidebar.radio("Navigasi Proyek", pages)

st.sidebar.divider()
st.sidebar.markdown("**Dataset**")
st.sidebar.write("MTA Subway Hourly Ridership")
st.sidebar.write("Februari 2022 – Desember 2023")
st.sidebar.write("426 station complexes")
st.sidebar.caption("CRISP-DM Project")

# =====================================================
# RINGKASAN
# =====================================================

if page == "Ringkasan Dashboard":

    st.header("Ringkasan Analisis Metro NYC")
    st.write(
        "Dashboard ini menyajikan analisis permintaan penumpang "
        "subway berdasarkan waktu dan stasiun serta pemodelan "
        "prediksi jumlah penumpang."
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total observasi", "7.034.112")
    c2.metric("Jumlah stasiun", "426")
    c3.metric("Missing ridership", "154.062")
    c4.metric("Data setelah feature engineering", "6.598.631")

    st.subheader("Temuan utama")

    a, b, c = st.columns(3)
    a.metric("Jam puncak", "17.00", "Rata-rata 675,68")
    b.metric("Stasiun teratas", "Times Sq-42 St")
    b.metric("Total ridership", "75,16 juta")
    c.metric("Bulan tertinggi", "Oktober 2023")

    if metrics:
        st.subheader("Ringkasan hasil pemodelan")
        best = metrics.get("best_model", "Belum tersedia")
        st.metric("Model terbaik berdasarkan RMSE", best)
        st.json(metrics.get("models", {}))
    else:
        st.info(
            "Hasil model belum tersedia. Jalankan script pelatihan "
            "agar KPI evaluasi muncul di dashboard."
        )

    st.subheader("Alur CRISP-DM")
    st.markdown("""
    1. Business Understanding – memahami kebutuhan analisis permintaan.
    2. Data Understanding – memeriksa struktur dan kualitas data.
    3. Data Preparation – membersihkan dan membentuk fitur.
    4. Modeling – melatih model prediksi.
    5. Evaluation – menilai performa model.
    6. Deployment – menyajikan hasil melalui dashboard Streamlit.
    """)

# =====================================================
# 1. BUSINESS UNDERSTANDING
# =====================================================

elif page == "1. Business Understanding":

    st.header("1. Business Understanding")

    st.subheader("Latar Belakang")
    st.write("""
    Permintaan penumpang subway berubah berdasarkan waktu dan lokasi.
    Pemanfaatan data historis dapat membantu memahami pola permintaan
    dan mendukung perencanaan operasional transportasi.
    """)

    st.subheader("Masalah Bisnis")
    st.info("""
    Belum optimalnya pemanfaatan data historis jumlah penumpang
    subway berdasarkan stasiun dan waktu untuk memahami pola
    permintaan transportasi serta memprediksi jumlah penumpang
    pada periode berikutnya, sehingga perencanaan operasional
    transportasi belum dapat dilakukan secara optimal berdasarkan
    pola permintaan penumpang.
    """)

    st.subheader("Tujuan Bisnis")
    st.markdown("""
    - Mengidentifikasi pola penumpang berdasarkan jam.
    - Mengetahui stasiun dengan permintaan tertinggi.
    - Menganalisis perbedaan weekday dan weekend.
    - Membangun model prediksi ridership per stasiun dan waktu.
    - Menyediakan informasi untuk mendukung perencanaan operasional.
    """)

    st.subheader("KPI keberhasilan")

    st.write("""
    KPI teknis model yang digunakan adalah MAE, RMSE, dan R².
    MAE mengukur rata-rata besar kesalahan prediksi, RMSE memberi
    penalti lebih besar pada kesalahan ekstrem, sedangkan R²
    mengukur proporsi variasi target yang dapat dijelaskan model.
    """)

    if metrics:
        for model_name, values in metrics["models"].items():
            st.markdown(f"**{model_name}**")
            x, y, z = st.columns(3)
            x.metric("MAE", f"{values['MAE']:,.3f}")
            y.metric("RMSE", f"{values['RMSE']:,.3f}")
            z.metric("R²", f"{values['R2']:.4f}")
    else:
        st.warning("KPI model menunggu hasil pelatihan.")

    st.subheader("Stakeholder")
    st.markdown("""
    - Pengelola operasional transportasi.
    - Perencana kapasitas layanan.
    - Pengelola stasiun.
    - Analis data transportasi.
    """)

# =====================================================
# 2. DATA UNDERSTANDING
# =====================================================

elif page == "2. Data Understanding":

    st.header("2. Data Understanding")

    st.subheader("Sumber data")
    st.write(
        "Dataset Metro_NYC dari UCTB Urban Dataset, bersumber "
        "dari MTA Subway Hourly Ridership."
    )
    st.markdown(
        "[Dokumentasi UCTB](https://uctb.github.io/UCTB/md_file/urban_dataset.html)"
    )

    x, y, z = st.columns(3)
    x.metric("Jumlah baris", "7.034.112")
    y.metric("Jumlah station complex", "426")
    z.metric("Interval data", "60 menit")

    st.write(
        "**Periode observasi:** 1 Februari 2022 pukul 00.00 "
        "sampai 20 Desember 2023 pukul 23.00."
    )

    st.subheader("Deskripsi variabel")
    variables = pd.DataFrame({
        "Variabel": [
            "timestamp", "station_id", "station_name",
            "latitude", "longitude", "ridership"
        ],
        "Tipe/keterangan": [
            "Datetime – waktu observasi",
            "ID stasiun",
            "Nama station complex",
            "Koordinat lintang",
            "Koordinat bujur",
            "Jumlah penumpang"
        ]
    })
    st.dataframe(variables, use_container_width=True)

    st.subheader("Kualitas data")

    if quality:
        q1, q2, q3, q4 = st.columns(4)
        q1.metric("Missing ridership", f"{quality['missing_ridership']:,}")
        q2.metric("Missing (%)", f"{quality['missing_percent']:.2f}%")
        q3.metric("Duplikat", f"{quality['duplicate_timestamp_station']:,}")
        q4.metric("Outlier IQR", f"{quality['outlier_count_iqr']:,}")

        st.markdown("**Statistik ridership valid**")
        stat = pd.DataFrame({
            "Ukuran": ["Minimum", "Maksimum", "Rata-rata", "Standar deviasi",
                       "Q1", "Median", "Q3"],
            "Nilai": [
                quality["min"], quality["max"], quality["mean"],
                quality["stddev"], quality["q1"], quality["median"],
                quality["q3"]
            ]
        })
        st.dataframe(stat, use_container_width=True)

        st.write(
            f"Batas bawah outlier IQR: **{quality['outlier_lower_bound']:.2f}**. "
            f"Batas atas: **{quality['outlier_upper_bound']:.2f}**."
        )
        st.caption(
            "Outlier diidentifikasi menggunakan aturan 1,5 × IQR. "
            "Nilai ekstrem tidak otomatis dihapus karena bisa "
            "merepresentasikan permintaan penumpang yang benar-benar tinggi."
        )
    else:
        st.warning(
            "Statistik outlier belum tersedia. Jalankan "
            "scripts/08_data_quality.py terlebih dahulu."
        )

    st.subheader("Interpretasi kualitas data")
    st.write("""
    Nilai ridership negatif dari data mentah diperlakukan sebagai
    missing value. Missing value tidak diubah menjadi nol agar
    tidak ditafsirkan sebagai tidak ada penumpang.
    """)

# =====================================================
# 3. EDA
# =====================================================

elif page == "3. Exploratory Data Analysis":

    st.header("3. Exploratory Data Analysis")

    if hourly.empty and weekly.empty and stations.empty and monthly.empty:
        st.error(
            "Data EDA belum terbaca. Periksa folder data/eda atau eda "
            "di repository GitHub. Buka Diagnostik file aplikasi di sidebar."
        )

    if not hourly.empty:
        st.subheader("A. Pola rata-rata ridership berdasarkan jam")

        jam = st.slider("Filter jam", 0, 23, (0, 23))
        h = hourly[hourly.hour.between(jam[0], jam[1])]

        fig = px.line(
            h, x="hour", y="average_ridership",
            markers=True, title="Rata-rata Ridership per Jam"
        )
        fig.update_layout(xaxis_title="Jam", yaxis_title="Rata-rata ridership")
        st.plotly_chart(fig, use_container_width=True)

        peak = hourly.loc[hourly.average_ridership.idxmax()]
        low = hourly.loc[hourly.average_ridership.idxmin()]

        st.info(
            f"Insight: jam tertinggi adalah {int(peak.hour):02d}.00 "
            f"({peak.average_ridership:,.2f}), sedangkan jam terendah "
            f"{int(low.hour):02d}.00 ({low.average_ridership:,.2f})."
        )

    if not weekly.empty:
        st.subheader("B. Perbandingan weekday dan weekend")

        w = weekly.copy()
        w["Kategori"] = w["is_weekend"].map({
            0: "Weekday", 1: "Weekend"
        })

        fig = px.line(
            w, x="hour", y="average_ridership",
            color="Kategori", markers=True,
            title="Pola Ridership Weekday vs Weekend"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Insight: grafik membandingkan rata-rata ridership per jam "
            "antara hari kerja dan akhir pekan."
        )

    if not stations.empty:
        st.subheader("C. Top stasiun berdasarkan total ridership")

        n = st.selectbox("Jumlah stasiun", [5, 10], index=1)
        s = stations.head(n).sort_values("total_ridership")

        fig = px.bar(
            s, x="total_ridership", y="station_name",
            orientation="h", text_auto=".2s",
            title=f"Top {n} Stasiun"
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(stations.head(n), use_container_width=True)

        top = stations.iloc[0]
        st.info(
            f"Insight: {top.station_name} memiliki total ridership "
            f"tertinggi sebesar {top.total_ridership:,.0f}."
        )

    if not monthly.empty:
        st.subheader("D. Tren total ridership bulanan")

        fig = px.line(
            monthly, x="period", y="total_ridership",
            markers=True, title="Total Ridership per Bulan"
        )
        st.plotly_chart(fig, use_container_width=True)

        peak_month = monthly.loc[monthly.total_ridership.idxmax()]
        st.info(
            f"Insight: total tertinggi tercatat pada {peak_month.period}, "
            f"sebanyak {peak_month.total_ridership:,.0f}. "
            "Desember 2023 tidak mencakup satu bulan penuh."
        )

# =====================================================
# 4. DATA PREPARATION
# =====================================================

elif page == "4. Data Preparation":

    st.header("4. Data Preparation")

    st.subheader("Proses cleaning dan transformasi")
    prep = pd.DataFrame({
        "Tahapan": [
            "Inspeksi dataset pickle",
            "Konversi matriks menjadi format long",
            "Pembuatan timestamp per jam",
            "Penanganan nilai negatif",
            "Validasi duplikat dan struktur",
            "Pembuatan fitur waktu",
            "Pembuatan fitur historis",
            "Penyimpanan data Parquet di HDFS"
        ],
        "Hasil": [
            "426 stasiun dan 16.512 slot waktu",
            "7.034.112 baris",
            "Interval 60 menit",
            "Nilai negatif menjadi NULL",
            "Tidak ditemukan kombinasi duplikat timestamp-stasiun",
            "year, month, day, hour, day_of_week, is_weekend",
            "lag_1, lag_24, lag_168, rolling_mean_24",
            "Data tersimpan dalam Parquet Snappy"
        ]
    })
    st.dataframe(prep, use_container_width=True)

    a, b = st.columns(2)
    a.metric("Baris sebelum fitur", "7.034.112")
    b.metric("Baris setelah fitur", "6.598.631")

    st.subheader("Fitur yang digunakan")
    st.write("""
    Target prediksi adalah ridership. Fitur historis mencakup
    ridership satu jam, 24 jam, dan 168 jam sebelumnya serta
    rata-rata 24 jam sebelumnya. Fitur waktu dan identitas stasiun
    digunakan untuk mewakili pola temporal dan perbedaan lokasi.
    """)

    st.subheader("Pembagian data latih dan uji")
    if metrics:
        a, b, c = st.columns(3)
        a.metric("Data latih", f"{metrics['train_rows']:,}")
        b.metric("Data uji", f"{metrics['test_rows']:,}")
        c.metric("Sampel pelatihan", f"{metrics['training_sample_rows']:,}")
        st.write(
            f"Cutoff waktu: **{metrics['cutoff_date']}**. "
            "Data sebelum cutoff digunakan untuk pelatihan dan "
            "data setelahnya untuk pengujian."
        )
    else:
        st.warning(
            "Jalankan script pelatihan model untuk menampilkan "
            "jumlah train-test aktual."
        )

    if not split_month.empty:
        fig = px.bar(
            split_month, x="period",
            y=["data_latih", "data_uji"],
            title="Pembagian Data per Bulan",
            barmode="stack"
        )
        st.plotly_chart(fig, use_container_width=True)

# =====================================================
# 5. MODELING
# =====================================================

elif page == "5. Modeling":

    st.header("5. Modeling")

    st.write("""
    Pemodelan menggunakan pendekatan regresi karena target yang
    diprediksi berupa nilai numerik jumlah penumpang.
    """)

    st.subheader("Model yang digunakan")

    model_info = pd.DataFrame({
        "Model": ["Linear Regression", "Random Forest Regressor"],
        "Peran": [
            "Baseline model untuk hubungan linear",
            "Model pembanding untuk pola non-linear"
        ],
        "Target": ["ridership", "ridership"]
    })
    st.dataframe(model_info, use_container_width=True)

    st.subheader("Fitur masukan")
    st.code(
        "station_id, hour, day_of_week, month, is_weekend, "
        "lag_1, lag_24, lag_168, rolling_mean_24"
    )

    if metrics:
        st.subheader("Konfigurasi eksperimen")
        st.json({
            "Cutoff train-test": metrics["cutoff_date"],
            "Jumlah data train": metrics["train_rows"],
            "Jumlah data test": metrics["test_rows"],
            "Sampel training": metrics["training_sample_rows"],
            "Model terbaik berdasarkan RMSE": metrics["best_model"]
        })
    else:
        st.warning(
            "Hasil pelatihan belum ditemukan. Jalankan "
            "scripts/07_train_models.py terlebih dahulu."
        )

# =====================================================
# 6. EVALUATION
# =====================================================

elif page == "6. Model Evaluation":

    st.header("6. Model Evaluation")

    if metrics:
        st.subheader("Perbandingan metrik model")

        rows = []
        for name, val in metrics["models"].items():
            rows.append({
                "Model": name,
                "MAE": val["MAE"],
                "RMSE": val["RMSE"],
                "R2": val["R2"]
            })

        result = pd.DataFrame(rows)
        st.dataframe(result, use_container_width=True)

        fig = px.bar(
            result, x="Model", y="RMSE", color="Model",
            title="Perbandingan RMSE (lebih rendah lebih baik)"
        )
        st.plotly_chart(fig, use_container_width=True)

        best = metrics["best_model"]
        st.success(f"Model dengan RMSE terendah: {best}")

        st.subheader("Interpretasi metrik")
        st.markdown("""
        - **MAE:** rata-rata selisih absolut antara prediksi dan aktual.
        - **RMSE:** sensitif terhadap kesalahan prediksi yang besar.
        - **R²:** proporsi variasi target yang dapat dijelaskan model.
        """)

    else:
        st.warning("Metrik evaluasi belum tersedia.")

    if not predictions.empty:
        st.subheader("Analisis residual")

        fig = px.histogram(
            predictions, x="residual", nbins=50,
            title="Distribusi Residual (Aktual - Prediksi)"
        )
        st.plotly_chart(fig, use_container_width=True)

        fig = px.scatter(
            predictions, x="ridership", y="prediction",
            opacity=0.4,
            title="Nilai Aktual vs Prediksi"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Residual positif berarti prediksi lebih rendah daripada aktual; "
            "residual negatif berarti prediksi lebih tinggi."
        )

    if not importance.empty:
        st.subheader("Feature importance Random Forest")

        imp = importance.head(15).sort_values("importance")
        fig = px.bar(
            imp, x="importance", y="feature",
            orientation="h",
            title="15 Fitur dengan Importance Tertinggi"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Bias dan etika data")
    st.markdown("""
    - Data historis tidak selalu mewakili kondisi masa depan.
    - Missing value dapat memengaruhi representasi stasiun dan waktu.
    - Fitur eksternal seperti gangguan layanan, cuaca, dan acara besar
      belum tentu tercakup dalam model.
    - Prediksi merupakan alat bantu keputusan, bukan pengganti
      pertimbangan pengelola transportasi.
    """)

# =====================================================
# 7. PREDICTION
# =====================================================

elif page == "7. Prediction & Simulation":

    st.header("7. Prediction & Simulation")

    if not predictions.empty:
        stations_available = sorted(
            predictions["station_name"].dropna().unique()
        )

        selected = st.selectbox(
            "Pilih stasiun",
            stations_available
        )

        subset = predictions[
            predictions["station_name"] == selected
        ].copy()

        subset["timestamp"] = pd.to_datetime(subset["timestamp"])
        subset = subset.sort_values("timestamp")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=subset["timestamp"],
            y=subset["ridership"],
            name="Aktual",
            mode="lines"
        ))
        fig.add_trace(go.Scatter(
            x=subset["timestamp"],
            y=subset["prediction"],
            name="Prediksi",
            mode="lines"
        ))
        fig.update_layout(
            title=f"Aktual vs Prediksi: {selected}",
            xaxis_title="Waktu",
            yaxis_title="Ridership"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            subset[[
                "timestamp", "ridership", "prediction", "residual"
            ]].tail(100),
            use_container_width=True
        )

        st.caption(
            "Grafik ini menunjukkan sampel prediksi pada data uji, "
            "bukan ramalan masa depan secara langsung."
        )
    else:
        st.warning(
            "File prediction_sample.csv belum tersedia. "
            "Jalankan proses pelatihan dan penyimpanan prediksi."
        )

# =====================================================
# 8. REKOMENDASI
# =====================================================

elif page == "8. Business Recommendations":

    st.header("8. Business Recommendations")

    st.subheader("Rekomendasi berbasis temuan EDA")

    st.markdown("""
    1. **Perencanaan jam sibuk:** hasil EDA menunjukkan rata-rata
       tertinggi pada pukul 17.00. Pengelola dapat mengevaluasi
       kebutuhan kapasitas layanan pada periode sore.
    2. **Fokus stasiun ramai:** Times Sq-42 St memiliki total
       ridership tertinggi pada daftar 10 stasiun. Stasiun dengan
       permintaan tinggi layak menjadi prioritas pemantauan.
    3. **Perencanaan kalender:** pola weekday dan weekend perlu
       dipertimbangkan secara terpisah dalam perencanaan layanan.
    """)

    st.subheader("Keterkaitan dengan hasil model")

    if metrics:
        best = metrics["best_model"]
        st.write(
            f"Model dengan RMSE terendah dalam eksperimen adalah "
            f"**{best}**. Model ini dapat dipertimbangkan sebagai "
            "alat bantu estimasi ridership, dengan tetap memperhatikan "
            "besar kesalahan dan keterbatasan data."
        )
    else:
        st.warning(
            "Rekomendasi berbasis performa model menunggu hasil evaluasi."
        )

    st.info(
        "Rekomendasi operasional merupakan implikasi analitis dari "
        "pola data, bukan bukti bahwa perubahan operasional tertentu "
        "pasti meningkatkan kinerja transportasi."
    )

# =====================================================
# 9. CONTRIBUTION
# =====================================================

elif page == "9. Contribution & Reflection":

    st.header("9. Contribution & Reflection")

    st.subheader("Kontribusi anggota kelompok")

    st.write(
        "Isi bagian ini berdasarkan pekerjaan yang benar-benar "
        "dilakukan dan kesepakatan seluruh anggota."
    )

    contribution = pd.DataFrame({
        "Anggota": ["Nama anggota 1", "Nama anggota 2"],
        "Tugas": [
            "Contoh: Data preparation dan EDA",
            "Contoh: Modeling dan evaluasi"
        ],
        "Persentase": ["50%", "50%"]
    })
    st.dataframe(contribution, use_container_width=True)

    st.warning(
        "Ganti contoh anggota dan persentase dengan identitas serta "
        "kontribusi sebenarnya. Jangan mengklaim pekerjaan anggota lain."
    )

    st.subheader("Keterbatasan")
    st.markdown("""
    - Periode dataset terbatas pada Februari 2022 sampai Desember 2023.
    - Terdapat missing value pada ridership.
    - Faktor eksternal seperti cuaca, gangguan layanan, dan acara
      khusus belum seluruhnya dianalisis.
    - Kinerja model bergantung pada kualitas fitur historis.
    """)

    st.subheader("Rencana pengembangan")
    st.markdown("""
    - Menambahkan data cuaca dan gangguan layanan.
    - Menguji model time-series lanjutan.
    - Memperbarui model secara berkala dengan data terbaru.
    - Mengembangkan dashboard menjadi alat pemantauan operasional.
    """)

    st.subheader("Penggunaan AI generatif")
    st.write("""
    Penggunaan ChatGPT untuk membantu penyusunan kode, struktur
    analisis, dan interpretasi awal harus dicatat pada lampiran.
    Hasil kode dan analisis perlu diperiksa kembali terhadap
    dataset dan hasil eksekusi aktual.
    """)

# =====================================================
# FOOTER
# =====================================================

st.divider()
st.caption(
    "Metro NYC Analytics | UAS Kecerdasan Buatan dan "
    "Inteligensia Bisnis | 2026"
)
