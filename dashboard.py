import streamlit as st
import pandas as pd
import ast
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import numpy as np

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Cocokin Dashboard", page_icon="🎯", layout="wide")
sns.set_theme(style="whitegrid")

# --- DATABASE SOFT SKILLS LOKAL ---
SOFT_SKILLS_DB = {
    "communication", "leadership", "problem solving", "time management",
    "teamwork", "adaptability", "analytical", "critical thinking", 
    "interpersonal", "collaboration", "organization", "creativity", "negotiation",
}

# --- CACHE DATA ---
@st.cache_data
def load_data():
    # Menggunakan file versi 2 yang memiliki fitur pemisahan skill
    df = pd.read_csv("cocokin_engineered.csv")
    
    # Parse string yang menyerupai list menjadi tipe data list sungguhan
    list_columns = [
        'candidate_skills', 'req_soft_skills', 'req_tech_skills', 
        'cand_soft_skills', 'cand_tech_skills', 'missing_skills'
    ]
    for col in list_columns:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else [])
            
    # Menghitung panjang/jumlah skill untuk visualisasi agregat
    if 'req_tech_skills' in df.columns:
        df['req_tech_count'] = df['req_tech_skills'].apply(len)
        df['req_soft_count'] = df['req_soft_skills'].apply(len)
        
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Gagal memuat data cocokin_engineered_2.csv. Error: {e}")
    st.stop()

# ==========================================
# GLOBAL FILTER
# ==========================================
col_logo, col_title = st.columns([0.1, 8]) # Mengatur porsi lebar kolom
with st.sidebar:

    st.image(
        "cocokinLogo.svg",
        width=180
    )

    st.markdown("### Cocokin Dashboard")

    st.divider()

    st.header("🔍 Filter")

    selected_sector_filter = st.multiselect(
        "Pilih Sektor Industri",
        options=sorted(df["industry_sector_job"].dropna().unique()),
        default=sorted(df["industry_sector_job"].dropna().unique())
    )

filtered_df = df[
    df["industry_sector_job"].isin(selected_sector_filter)
].copy()

if filtered_df.empty:
    st.warning("Tidak ada data yang sesuai filter.")
    st.stop()

df = filtered_df

# --- HEADER APP ---
with col_title:
    st.title("Macro Career Gap & Market Analysis")
    st.markdown("Pemetaan kesenjangan kualifikasi tenaga kerja dengan fokus pada Tech vs Soft Skills.")
st.divider()

# ==========================================
# EXECUTIVE SUMMARY
# ==========================================

st.subheader("📈 Executive Summary")

all_tech_skills = set(
    skill
    for skills in df["req_tech_skills"]
    for skill in skills
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Lowongan",
        f"{len(df):,}"
    )

with col2:
    st.metric(
        "Total Profesi",
        f"{df['job_title'].nunique():,}"
    )

with col3:
    st.metric(
        "Tech Skills Unik",
        f"{len(all_tech_skills):,}"
    )

with col4:
    avg_salary = df["avg_salary"].mean()

    st.metric(
        "Rata-rata Gaji",
        f"${avg_salary:,.0f}"
        if pd.notna(avg_salary)
        else "-"
    )

st.divider()

# --- NAVIGASI TABS ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Market Insights",
    "⚖️ Gap Analysis",
    "💼 Eksplorasi Profesi",
    "💰 Economic Analysis"
])

# ==========================================
# TAB 1: MARKET INSIGHTS
# ==========================================
with tab1:
    st.header("Proporsi Kebutuhan Industri Saat Ini")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top 10 Tech Skills Paling Dicari")
        all_req_tech = [skill for sublist in df['req_tech_skills'] for skill in sublist]
        top_tech = pd.DataFrame(Counter(all_req_tech).most_common(10), columns=['Skill', 'Frequency'])
        top_skill = top_tech.iloc[0]["Skill"]
        top_freq = top_tech.iloc[0]["Frequency"]

        st.success(
            f"💡 Insight: '{top_skill}' merupakan skill teknis yang paling banyak dicari pasar dengan {top_freq} permintaan."
        )
        
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.barplot(x='Frequency', y='Skill', data=top_tech, ax=ax, palette='mako')
        ax.set_xlabel('Jumlah Permintaan di Pasar')
        ax.set_ylabel('')
        st.pyplot(fig, use_container_width = True)

    with col2:
        st.subheader("Top 10 Soft Skills Paling Dicari")
        all_req_soft = [skill for sublist in df['req_soft_skills'] for skill in sublist]
        top_soft = pd.DataFrame(Counter(all_req_soft).most_common(10), columns=['Skill', 'Frequency'])
        top_soft_skill = top_soft.iloc[0]["Skill"]
        top_soft_freq = top_soft.iloc[0]["Frequency"]

        st.success(
            f"💡 Insight: '{top_soft_skill}' merupakan soft skill yang paling banyak dicari dengan {top_soft_freq} permintaan."
        )
        
        fig2, ax2 = plt.subplots(figsize=(8, 5))
        sns.barplot(x='Frequency', y='Skill', data=top_soft, ax=ax2, palette='flare')
        ax2.set_xlabel('Jumlah Permintaan di Pasar')
        ax2.set_ylabel('')
        st.pyplot(fig2, use_container_width = True)


# ==========================================
# TAB 2: GAP ANALYSIS (TECH VS SOFT)
# ==========================================
with tab2:
    st.header("Kelemahan Terbesar Kandidat di Pasar")
    st.write("Menganalisis jenis keahlian yang paling sering gagal dipenuhi oleh pelamar.")
    
    # Ekstraksi dan pemisahan missing skills
    all_missing_tech = []
    all_missing_soft = []
    
    for skills in df['missing_skills']:
        for s in skills:
            if s.lower() in SOFT_SKILLS_DB:
                all_missing_soft.append(s)
            else:
                all_missing_tech.append(s)
                
    col_gap1, col_gap2 = st.columns(2)
    
    with col_gap1:
        st.subheader("⚠️ Top Kesenjangan Tech Skills")
        top_miss_tech = pd.DataFrame(
            Counter(all_missing_tech).most_common(10),
            columns=["Skill", "Frequency"]
        )

        top_miss_tech["Percent"] = (
            top_miss_tech["Frequency"]
            / len(df)
            * 100
        ).round(1)

        st.dataframe(
            top_miss_tech[["Skill", "Percent"]],
            use_container_width=True
        )

        if not top_miss_tech.empty:
            st.warning(
                f"""
                Skill gap terbesar saat ini adalah
                **{top_miss_tech.iloc[0]['Skill']}**
                yang tidak dimiliki oleh sekitar
                **{top_miss_tech.iloc[0]['Percent']}%**
                kandidat.
                """
            )
        
        fig3, ax3 = plt.subplots(figsize=(7, 5))
        sns.barplot(x='Frequency', y='Skill', data=top_miss_tech, ax=ax3, palette='Reds_r')
        ax3.set_xlabel('Frekuensi Kegagalan Pemenuhan')
        ax3.set_ylabel('')
        st.pyplot(fig3, use_container_width = True)
        
    with col_gap2:
        st.subheader("⚠️ Top Kesenjangan Soft Skills")
        top_miss_soft = pd.DataFrame(Counter(all_missing_soft).most_common(10), columns=['Skill', 'Frequency'])
        
        fig4, ax4 = plt.subplots(figsize=(7, 5))
        sns.barplot(x='Frequency', y='Skill', data=top_miss_soft, ax=ax4, palette='Oranges_r')
        ax4.set_xlabel('Frekuensi Kegagalan Pemenuhan')
        ax4.set_ylabel('')
        st.pyplot(fig4, use_container_width = True)


# ==========================================
# TAB 3: EKSPLORASI PROFESI
# ==========================================
with tab3:
    st.header("Analisis Target Profesi Spesifik")
    
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        selected_sector = st.selectbox("Pilih Sektor Industri:", df['industry_sector_job'].unique())
    with col_f2:
        sector_jobs = df[df['industry_sector_job'] == selected_sector]['job_title'].unique()
        selected_job = st.selectbox("Pilih Nama Profesi/Jabatan:", sector_jobs)
    
    job_data = df[(df['industry_sector_job'] == selected_sector) & (df['job_title'] == selected_job)]
    st.divider()
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Rata-rata Market Demand Score", f"{job_data['market_demand_score'].mean():.2f} / 10")
    m2.metric("Rata-rata Pengalaman Diminta", f"{job_data['minimum_experience_years'].mean():.1f} Tahun")
    
    avg_salary = job_data['avg_salary'].mean()
    m3.metric("Rata-rata Estimasi Gaji", f"${avg_salary:,.0f}" if pd.notna(avg_salary) else "Data tidak tersedia")
    
    st.write("")
    st.subheader(f"Pilar Keahlian untuk '{selected_job}'")
    
    # Menggabungkan semua required skills untuk pekerjaan ini
    job_tech_list = [s for sublist in job_data['req_tech_skills'] for s in sublist]
    job_soft_list = [s for sublist in job_data['req_soft_skills'] for s in sublist]
    
    c_tech, c_soft = st.columns(2)
    with c_tech:
        st.info("**Tech Skills Utama:**")
        for s, _ in Counter(job_tech_list).most_common(5):
            st.write(f"⚙️ {s.title()}")
            
    with c_soft:
        st.success("**Soft Skills Utama:**")
        for s, _ in Counter(job_soft_list).most_common(5):
            st.write(f"🤝 {s.title()}")


# ==========================================
# TAB 4: ECONOMIC ANALYSIS
# ==========================================
with tab4:
    st.header("Nilai Ekonomi dari Sebuah Keahlian")
    st.write("Menganalisis korelasi antara tuntutan kualifikasi dengan penawaran gaji di pasar.")
    
    col_eco1, col_eco2 = st.columns(2)
    
    with col_eco1:
        st.subheader("Distribusi Gaji vs Jumlah Tech Skills")
        st.write("Apakah menuntut lebih banyak keahlian teknis berbanding lurus dengan gaji yang ditawarkan?")
        
        # Filter data gaji untuk ditampilkan
        df_salary = df.dropna(subset=['avg_salary']).copy()
        
        fig5, ax5 = plt.subplots(figsize=(7, 5))
        
        # MENGGUNAKAN REGPLOT UNTUK STORYTELLING VISUAL (Ada Garis Tren)
        sns.regplot(
            x='req_tech_count', 
            y='avg_salary', 
            data=df_salary, 
            ax=ax5, 
            scatter_kws={'alpha':0.3, 'color': '#2563EB'}, # Biru utama
            line_kws={'color': '#F59E0B', 'linewidth': 2}  # Garis tren warna oranye/aksen
        )
        
        ax5.set_xlabel('Jumlah Tech Skills yang Diminta')
        ax5.set_ylabel('Gaji Bulanan (USD)')
        ax5.set_ylim(0, df_salary['avg_salary'].quantile(0.95)) 
        
        # Mencegah grafik terpotong
        fig5.tight_layout()
        st.pyplot(fig5, use_container_width=True)
        
        # Menambahkan Storytelling Text
        st.info("💡 **Insight:** Garis tren menunjukkan korelasi sebenarnya. Seringkali, menuntut terlalu banyak skill (>10) tidak selalu berarti gaji yang ditawarkan lebih tinggi. Posisi bergaji tertinggi biasanya berfokus pada 3-7 *core skills* yang sangat spesifik.")
        
    with col_eco2:
        st.subheader("Rata-rata Gaji Berdasarkan Tingkat Kesenjangan")
        st.write("Seberapa besar potensi gaji yang 'terlewatkan' akibat kesenjangan edukasi?")
        
        def label_edu_gap(gap):
            if gap == 0:
                return "0\n(Memenuhi Syarat)"
            else:
                return f"{int(gap)}\n(Kurang {int(gap)} Tingkat)"
                
        df_salary['edu_gap_desc'] = df_salary['edu_gap'].apply(label_edu_gap)
        order_list = sorted(df_salary['edu_gap_desc'].unique())
        
        fig6, ax6 = plt.subplots(figsize=(7, 5))
        sns.barplot(x='edu_gap_desc', y='avg_salary', data=df_salary, ax=ax6, palette='viridis', order=order_list, errorbar=None)
        
        ax6.set_xlabel('Tingkat Kesenjangan Gelar (Edu Gap)')
        ax6.set_ylabel('Rata-rata Gaji Lowongan (USD)')
        
        # --- PERBAIKAN LABEL X-AXIS ---
        # Memutar teks label agar tidak saling menabrak dan meratakan posisinya
        ax6.set_xticklabels(ax6.get_xticklabels(), rotation=20, ha='center', fontsize=9)
        
        # Menambahkan tight_layout agar label yang diputar tidak keluar batas frame
        fig6.tight_layout()
        
        st.pyplot(fig6, use_container_width=True)

st.caption("Dikembangkan oleh Tim Cocokin © 2026")