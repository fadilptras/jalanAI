import streamlit as st
import pandas as pd
import math
import numpy as np

import joblib
try:
    from tensorflow.keras.models import load_model
    MODEL_AVAILABLE = True
except ImportError:
    MODEL_AVAILABLE = False

# Konfig
st.set_page_config(
    page_title="Prediksi & Optimasi Harga Pembangunan Jalan",
    page_icon="🛣️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Hero Header
st.markdown("""
<div class="hero-wrap">
    <div class="hero-badge">⬡ Road Infrastructure Intelligence</div>
    <h1 class="hero-title">Optimasi Proyek <span>Jalan</span></h1>
    <p class="hero-sub">
        Prediksi harga satuan via <strong style="color:#F0F4FF">Jaringan Syaraf Tiruan</strong> &nbsp;·&nbsp;
        Optimasi anggaran via <strong style="color:#F0F4FF">Fractional Greedy</strong>
    </p>
    <div class="hero-road"></div>
</div>
""", unsafe_allow_html=True)

# SIDEBAR PARAMETER INPUT
with st.sidebar:
    st.markdown("### ⚙ Parameter")

    tahun_prediksi = st.number_input("Tahun Prediksi", min_value=2025, max_value=2030, value=2026)
    target_panjang = st.number_input("Panjang Jalan (m)", min_value=10, value=500, step=10)
    lebar_jalan    = st.number_input("Lebar Jalan (m)", min_value=1.0, value=5.0, step=0.5)
    tebal_lpa      = st.number_input("Ketebalan LPA (m)", min_value=0.05, value=0.15, step=0.05, format="%.2f")
    ppn_persen     = st.slider("PPN (%)", min_value=0, max_value=15, value=11)

    st.markdown("---")
    st.markdown("### 💰 Anggaran")
    batas_anggaran = st.number_input("Maksimal Budget (Rp)", min_value=1_000_000, value=100_000_000, step=1_000_000)

    st.markdown("---")
    tombol_kalkulasi = st.button("Prediksi & Optimasi  →")

# FUNGSI LOGIKA
def get_jst_prediction(tahun):
    try:
        if not MODEL_AVAILABLE:
            raise Exception("TensorFlow tidak ter-install.")
        model = load_model('model_jst_jalan.h5')
        scaler_tahun = joblib.load('scaler_tahun.pkl')
        scaler_harga = joblib.load('scaler_harga.pkl')
        tahun_scaled = scaler_tahun.transform([[tahun]])[0][0]
        input_lpa      = np.array([[tahun_scaled, 1, 0, 0, 0]])
        input_pelaburan = np.array([[tahun_scaled, 0, 1, 0, 0]])
        input_burda    = np.array([[tahun_scaled, 0, 0, 1, 0]])
        input_latasir  = np.array([[tahun_scaled, 0, 0, 0, 1]])
        harga_lpa      = scaler_harga.inverse_transform(model.predict(input_lpa, verbose=0))[0][0]
        harga_pelaburan = scaler_harga.inverse_transform(model.predict(input_pelaburan, verbose=0))[0][0]
        harga_burda    = scaler_harga.inverse_transform(model.predict(input_burda, verbose=0))[0][0]
        harga_latasir  = scaler_harga.inverse_transform(model.predict(input_latasir, verbose=0))[0][0]
        return {"LPA": float(harga_lpa), "Pelaburan": float(harga_pelaburan),
                "Burda": float(harga_burda), "Latasir": float(harga_latasir)}
    except Exception as e:
        st.warning(f"Mode Simulasi — model AI belum ditemukan: {e}")
        return {"LPA": 490267.11, "Pelaburan": 15802.17, "Burda": 33870.81, "Latasir": 101304.44}

def kalkulasi_ideal(harga, panjang, lebar, tebal_lpa, ppn):
    vol_lpa       = panjang * lebar * tebal_lpa
    vol_pelaburan = panjang * lebar * 2.5
    vol_burda     = panjang * lebar * 1.0
    vol_latasir   = panjang * lebar * 1.0
    total_lpa       = vol_lpa       * harga["LPA"]
    total_pelaburan = vol_pelaburan * harga["Pelaburan"]
    total_burda     = vol_burda     * harga["Burda"]
    total_latasir   = vol_latasir   * harga["Latasir"]
    subtotal    = total_lpa + total_pelaburan + total_burda + total_latasir
    total_ppn   = subtotal * (ppn / 100)
    total_ideal = subtotal + total_ppn
    harga_per_meter = total_ideal / panjang
    return total_ideal, harga_per_meter, subtotal, total_ppn

# MAIN DISPLAY
if tombol_kalkulasi:
    with st.spinner("Memproses prediksi AI & kalkulasi optimasi…"):
        harga_prediksi = get_jst_prediction(tahun_prediksi)
        total_ideal, harga_per_meter, subtotal, total_ppn = kalkulasi_ideal(
            harga_prediksi, target_panjang, lebar_jalan, tebal_lpa, ppn_persen
        )

    # ── PREDIKSI JST ──────────────────
    st.markdown('<div class="section-label">Prediksi Harga Satuan — JST</div>', unsafe_allow_html=True)

    items = [
        ("LPA", "m³",  harga_prediksi["LPA"],       "🪨", "#E8C547"),
        ("Pelaburan Keras", "Ltr", harga_prediksi["Pelaburan"], "🛢️", "#5EAAFF"),
        ("Burda", "m²", harga_prediksi["Burda"],     "⬛", "#4ECDC4"),
        ("Latasir", "m²", harga_prediksi["Latasir"], "🛣️", "#A78BFA"),
    ]
    cols = st.columns(4)
    for col, (label, unit, val, icon, color) in zip(cols, items):
        col.markdown(f"""
        <div class="metric-card" style="--accent-color:{color}">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-unit">/ {unit}</div>
            <div class="metric-value">Rp {val:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── RAB IDEAL ─────────────────────
    st.markdown('<div class="section-label">Estimasi RAB Ideal</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="rab-card">
        <div>
            <div class="rab-detail">
                Target Panjang &nbsp;→&nbsp; <span style="color:#F0F4FF">{target_panjang:,} m</span><br>
                Subtotal &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;→&nbsp; <span style="color:#F0F4FF">Rp {subtotal:,.2f}</span><br>
                PPN {ppn_persen}% &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;→&nbsp; <span style="color:#F0F4FF">Rp {total_ppn:,.2f}</span><br>
                Harga / meter &nbsp;&nbsp;→&nbsp; <span style="color:#F0F4FF">Rp {harga_per_meter:,.2f}</span>
            </div>
        </div>
        <div>
            <div class="rab-total-label">Total Kebutuhan</div>
            <div class="rab-total-value">Rp {total_ideal:,.0f}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── GREEDY DECISION ───────────────
    st.markdown('<div class="section-label">Keputusan Optimasi — Fractional Greedy</div>', unsafe_allow_html=True)

    if batas_anggaran >= total_ideal:
        sisa = batas_anggaran - total_ideal
        st.markdown(f"""
        <div class="decision-ok">
            <div class="decision-icon">✅</div>
            <div>
                <div class="decision-title">Anggaran Mencukupi</div>
                <div class="decision-body">
                    Budget <strong>Rp {batas_anggaran:,.0f}</strong> cukup untuk membangun jalan
                    <strong>{target_panjang:,} meter</strong> sesuai spesifikasi penuh keempat lapis perkerasan.
                    Sisa saldo: <strong>Rp {sisa:,.0f}</strong>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        panjang_maksimal = math.floor(batas_anggaran / harga_per_meter)
        biaya_aktual     = panjang_maksimal * harga_per_meter
        sisa_saldo       = batas_anggaran - biaya_aktual
        pct              = round((panjang_maksimal / target_panjang) * 100, 1)

        # Road progress bar
        st.markdown(f"""
        <div class="road-viz-wrap">
            <div class="decision-title-warn">⚠ Anggaran Tidak Mencukupi — Target Dipangkas</div>
            <p style="font-size:0.8rem;color:var(--text-2);margin:0 0 0.5rem;">
                Sistem memangkas panjang jalan untuk menjaga 100% kualitas struktural keempat lapis perkerasan.
            </p>
            <div class="road-track">
                <div class="road-fill" style="width:{min(pct,100)}%">
                    <span class="road-fill-label">{pct}%</span>
                </div>
            </div>
            <div class="road-stats">
                <span>0 m</span>
                <span style="color:var(--accent-green)">Realisasi: {panjang_maksimal:,} m</span>
                <span>Target: {target_panjang:,} m</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="decision-warn">
            <div class="greedy-result-grid">
                <div class="greedy-stat">
                    <div class="greedy-stat-label">Panjang Optimal</div>
                    <div class="greedy-stat-value accent">{panjang_maksimal:,} m</div>
                </div>
                <div class="greedy-stat">
                    <div class="greedy-stat-label">Biaya Eksekusi</div>
                    <div class="greedy-stat-value">Rp {biaya_aktual:,.0f}</div>
                </div>
                <div class="greedy-stat">
                    <div class="greedy-stat-label">Sisa Saldo (Idle)</div>
                    <div class="greedy-stat-value muted">Rp {sisa_saldo:,.0f}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="idle-state">
        <div class="idle-road-art">— — — 🛣️ — — —</div>
        <p class="idle-msg">
            Atur parameter di panel kiri, lalu klik<br>
            <strong style="color:#8B95A8">Prediksi & Optimasi →</strong><br>
            untuk melihat hasil analisis.
        </p>
    </div>
    """, unsafe_allow_html=True)