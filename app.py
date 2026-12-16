import os
import re
import streamlit as st
import pandas as pd
import plotly.express as px
from pypdf import PdfReader
import docx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="PlagioGuard AI | TF-IDF & KNN",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. CUSTOM CSS UNTUK TAMPILAN MODERN
# ==========================================
st.markdown("""
<style>
    /* Import Font Inter */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Sembunyikan menu & footer bawaan Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Hero Banner Header */
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #2563eb 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(30, 58, 138, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.2);
        color: #7dd3fc;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        margin-bottom: 0.6rem;
        border: 1px solid rgba(125, 211, 252, 0.3);
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0;
        line-height: 1.25;
    }
    .hero-subtitle {
        font-size: 0.95rem;
        color: #cbd5e1;
        margin-top: 0.5rem;
        margin-bottom: 0;
    }

    /* Kartu Upload & Kontainer */
    .upload-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
    }
    .card-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #f8fafc;
        margin-bottom: 0.25rem;
    }
    .card-desc {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-bottom: 0.75rem;
    }

    /* Kartu Metrik Kustom */
    .metric-box {
        background: #1e293b;
        border-radius: 14px;
        padding: 1.2rem 1.4rem;
        border: 1px solid #334155;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .metric-label {
        font-size: 0.8rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 600;
    }
    .metric-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 0.3rem;
        word-break: break-word;
    }
    .status-danger { border-left: 5px solid #ef4444; }
    .status-warning { border-left: 5px solid #f59e0b; }
    .status-safe { border-left: 5px solid #10b981; }
    .status-info { border-left: 5px solid #3b82f6; }

    /* Pill Kata Kunci TF-IDF */
    .keyword-pill {
        display: inline-block;
        background: rgba(37, 99, 235, 0.2);
        color: #93c5fd;
        border: 1px solid rgba(59, 130, 246, 0.4);
        padding: 4px 12px;
        border-radius: 8px;
        font-size: 0.85rem;
        margin: 4px;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. FUNGSI EKSTRAKSI & PREPROCESSING
# ==========================================
def extract_text_from_bytes(file_bytes, filename):
    fname = filename.lower()
    text = ""
    try:
        if fname.endswith('.txt'):
            text = file_bytes.decode('utf-8', errors='ignore')
        elif fname.endswith('.pdf'):
            import io
            reader = PdfReader(io.BytesIO(file_bytes))
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "
        elif fname.endswith('.docx'):
            import io
            doc = docx.Document(io.BytesIO(file_bytes))
            for para in doc.paragraphs:
                text += para.text + " "
    except Exception as e:
        st.toast(f"Gagal membaca {filename}: {e}", icon="⚠️")
    return text

def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def load_local_dataset(folder_path="dataset"):
    docs = []
    if os.path.exists(folder_path):
        for fname in os.listdir(folder_path):
            if fname.lower().endswith(('.txt', '.pdf', '.docx')):
                full_path = os.path.join(folder_path, fname)
                with open(full_path, "rb") as f:
                    raw = extract_text_from_bytes(f.read(), fname)
                    clean = preprocess_text(raw)
                    if clean:
                        docs.append({"name": f"[Dataset] {fname}", "raw": raw, "clean": clean})
    return docs

# ==========================================
# 4. SIDEBAR KONFIGURASI ALGORITMA
# ==========================================
with st.sidebar:
    st.markdown("## ⚙️ Kontrol Parameter AI")
    st.caption("Sesuaikan sensitivitas deteksi kemiripan dokumen.")
    
    threshold = st.slider(
        "Batas Ambang Plagiarisme (%)",
        min_value=10, max_value=100, value=50, step=5,
        help="Dokumen dengan kemiripan di atas nilai ini akan ditandai sebagai indikasi plagiarisme."
    )

    use_local_dataset = st.toggle(
        "Gunakan Folder `dataset/` Lokal",
        value=True,
        help="Otomatis memuat seluruh file .pdf, .docx, dan .txt yang ada di dalam folder 'dataset'."
    )

    # Buat folder dataset otomatis jika belum ada agar user mudah menaruh file
    if not os.path.exists("dataset"):
        os.makedirs("dataset")

    local_docs = load_local_dataset("dataset") if use_local_dataset else []
    st.info(f"📂 Dokumen di folder `dataset/`: **{len(local_docs)} file**")

    st.divider()
    st.markdown("### 🧠 Arsitektur Model")
    st.markdown("""
    - **Ekstraksi Fitur:** `TF-IDF Vectorizer`
    - **Algoritma:** `K-Nearest Neighbor (KNN)`
    - **Metrik Jarak:** `Cosine Similarity`
    """)

# ==========================================
# 5. HEADER UTAMA (HERO SECTION)
# ==========================================
st.markdown("""
<div class="hero-banner">
    <div class="hero-badge">ARTIFICIAL INTELLIGENCE • NLP ENGINE</div>
    <h1 class="hero-title">Sistem Deteksi Kemiripan Dokumen & Plagiarisme</h1>
    <p class="hero-subtitle">Analisis kemiripan semantik berbasis pembobotan <b>TF-IDF</b> dan klasifikasi jarak tetangga terdekat <b>K-Nearest Neighbor (KNN)</b></p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 6. AREA UNGGAH DOKUMEN
# ==========================================
col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.markdown("""
    <div class="upload-card">
        <div class="card-title">📄 1. Dokumen Uji (Target)</div>
        <div class="card-desc">Unggah satu dokumen utama yang ingin diperiksa tingkat kemiripannya.</div>
    </div>
    """, unsafe_allow_html=True)
    target_file = st.file_uploader(
        "Pilih file Dokumen Uji (.pdf, .docx, .txt)",
        type=['pdf', 'docx', 'txt'],
        key="target_uploader",
        label_visibility="collapsed"
    )

with col_right:
    st.markdown("""
    <div class="upload-card">
        <div class="card-title">🗄️ 2. Dokumen Pembanding Tambahan</div>
        <div class="card-desc">Unggah file referensi tambahan (akan digabungkan dengan folder <code>dataset/</code>).</div>
    </div>
    """, unsafe_allow_html=True)
    reference_files = st.file_uploader(
        "Pilih file Dokumen Pembanding (.pdf, .docx, .txt)",
        type=['pdf', 'docx', 'txt'],
        accept_multiple_files=True,
        key="ref_uploader",
        label_visibility="collapsed"
    )

st.write("")
analyze_btn = st.button("🚀 Jalankan Analisis Deteksi Kemiripan", type="primary", use_container_width=True)

# ==========================================
# 7. PROSES & VISUALISASI HASIL
# ==========================================
if analyze_btn:
    if not target_file:
        st.warning("⚠️ Silakan unggah **Dokumen Uji (Target)** terlebih dahulu.")
        st.stop()

    # Kumpulkan semua dokumen pembanding (dari folder dataset + upload manual)
    all_references = list(local_docs)
    if reference_files:
        for ref in reference_files:
            raw_ref = extract_text_from_bytes(ref.read(), ref.name)
            clean_ref = preprocess_text(raw_ref)
            if clean_ref:
                all_references.append({"name": ref.name, "raw": raw_ref, "clean": clean_ref})

    if not all_references:
        st.warning("⚠️ Tidak ada dokumen pembanding. Unggah file pembanding atau masukkan file ke folder `dataset/`.")
        st.stop()

    with st.spinner("Menganalisis vektor TF-IDF dan menghitung jarak K-Nearest Neighbor..."):
        raw_target = extract_text_from_bytes(target_file.read(), target_file.name)
        clean_target = preprocess_text(raw_target)

        if not clean_target:
            st.error("❌ Teks pada dokumen uji kosong atau tidak dapat diekstrak (pastikan bukan hasil scan gambar).")
            st.stop()

        ref_names = [d["name"] for d in all_references]
        clean_refs = [d["clean"] for d in all_references]

        # Pembobotan TF-IDF
        corpus = clean_refs + [clean_target]
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(corpus)

        ref_vectors = tfidf_matrix[:-1]
        target_vector = tfidf_matrix[-1]

        # Algoritma KNN
        k_val = len(clean_refs)
        knn = NearestNeighbors(n_neighbors=k_val, metric='cosine', algorithm='brute')
        knn.fit(ref_vectors)
        distances, indices = knn.kneighbors(target_vector)

        # Susun DataFrame Hasil
        results = []
        for rank, (dist, idx) in enumerate(zip(distances[0], indices[0]), start=1):
            sim_score = max(0.0, min(100.0, (1 - dist) * 100))
            if sim_score >= threshold:
                status = "🚨 Terindikasi Plagiarisme"
                kategori = "Plagiarisme Tinggi"
            elif sim_score >= (threshold / 2):
                status = "⚠️ Kemiripan Sedang"
                kategori = "Kemiripan Sedang"
            else:
                status = "✅ Aman / Unik"
                kategori = "Aman"

            results.append({
                "Peringkat": rank,
                "Nama Dokumen Pembanding": ref_names[idx],
                "Tingkat Kemiripan (%)": round(float(sim_score), 2),
                "Cosine Distance": round(float(dist), 4),
                "Status": status,
                "Kategori": kategori
            })

        df_results = pd.DataFrame(results)

        # Ekstrak Top 10 Kata Kunci TF-IDF Tertinggi dari Dokumen Uji
        feature_names = vectorizer.get_feature_names_out()
        target_scores = target_vector.toarray().flatten()
        top_indices = target_scores.argsort()[::-1][:10]
        top_keywords = [(feature_names[i], round(target_scores[i], 3)) for i in top_indices if target_scores[i] > 0]

    # --- TAMPILAN RINGKASAN METRIK ---
    st.divider()
    top_sim = df_results.iloc[0]["Tingkat Kemiripan (%)"]
    top_doc = df_results.iloc[0]["Nama Dokumen Pembanding"]
    plagiat_count = len(df_results[df_results["Tingkat Kemiripan (%)"] >= threshold])

    if top_sim >= threshold:
        card_class = "status-danger"
        verdict_text = "Terindikasi Plagiarisme"
    elif top_sim >= (threshold / 2):
        card_class = "status-warning"
        verdict_text = "Kemiripan Sedang"
    else:
        card_class = "status-safe"
        verdict_text = "Dokumen Aman"

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="metric-box {card_class}">
            <div class="metric-label">Status Keseluruhan</div>
            <div class="metric-value">{verdict_text}</div>
        </div>""", unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-box {card_class}">
            <div class="metric-label">Kemiripan Tertinggi</div>
            <div class="metric-value">{top_sim}%</div>
        </div>""", unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric-box status-info">
            <div class="metric-label">Tetangga Terdekat (K=1)</div>
            <div class="metric-value" style="font-size:1.1rem;">{top_doc}</div>
        </div>""", unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="metric-box status-info">
            <div class="metric-label">Melebihi Ambang ({threshold}%)</div>
            <div class="metric-value">{plagiat_count} / {len(df_results)} Dokumen</div>
        </div>""", unsafe_allow_html=True)

    st.write("")

    # --- TAB DETAIL ANALISIS ---
    tab1, tab2, tab3 = st.tabs([
        "📋 Peringkat Tetangga Terdekat (KNN)",
        "📊 Grafik Visualisasi Kemiripan",
        "🔍 Kata Kunci TF-IDF & Pratinjau Teks"
    ])

    with tab1:
        st.dataframe(
            df_results[["Peringkat", "Nama Dokumen Pembanding", "Tingkat Kemiripan (%)", "Cosine Distance", "Status"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "Peringkat": st.column_config.NumberColumn("Rank", format="#%d", width="small"),
                "Tingkat Kemiripan (%)": st.column_config.ProgressColumn(
                    "Tingkat Kemiripan (%)",
                    format="%.2f%%",
                    min_value=0,
                    max_value=100,
                ),
                "Cosine Distance": st.column_config.NumberColumn("Jarak Cosine", format="%.4f")
            }
        )

    with tab2:
        color_map = {
            "Plagiarisme Tinggi": "#ef4444",
            "Kemiripan Sedang": "#f59e0b",
            "Aman": "#10b981"
        }
        fig = px.bar(
            df_results,
            x="Tingkat Kemiripan (%)",
            y="Nama Dokumen Pembanding",
            orientation="h",
            color="Kategori",
            color_discrete_map=color_map,
            text="Tingkat Kemiripan (%)",
            title="Perbandingan Persentase Kemiripan Dokumen Uji terhadap Dataset"
        )
        fig.add_vline(
            x=threshold, line_dash="dash", line_color="#38bdf8",
            annotation_text=f"Batas Ambang ({threshold}%)", annotation_position="top right"
        )
        fig.update_layout(
            yaxis={'categoryorder': 'total ascending'},
            xaxis_range=[0, 105],
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e2e8f0"),
            height=400
        )
        fig.update_traces(texttemplate='%{text}%', textposition='outside')
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.markdown("#### 🏷️ Top 10 Kata Kunci Dominan (Bobot TF-IDF Tertinggi)")
        st.caption("Kata-kata berikut memiliki bobot paling berpengaruh dalam menentukan vektor dokumen uji:")
        pills_html = "".join([f'<span class="keyword-pill">{word} <b>({score})</b></span>' for word, score in top_keywords])
        st.markdown(pills_html, unsafe_allow_html=True)

        st.write("")
        with st.expander("📄 Lihat Hasil Preprocessing Teks Dokumen Uji"):
            st.text_area("Teks Bersih (Case Folding & Cleaning):", clean_target, height=180, disabled=True)