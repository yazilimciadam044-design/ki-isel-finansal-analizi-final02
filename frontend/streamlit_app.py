# -*- coding: utf-8 -*-
import streamlit as st
import requests
import os
import sys

# Add parent directory to sys.path so we can import backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go

# .env dosyasını y\u00fckle
load_dotenv()

# --- Sayfa Ayarları ---
st.set_page_config(
    page_title="FinansAI \u2014 Ak\u0131ll\u0131 Finans Asistan\u0131",
    page_icon="\U0001F4B0",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Premium CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    /* ===== GLOBAL ===== */
    .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        background: #0a0a0f;
    }
    #MainMenu, footer, header {visibility: hidden;}

    /* ===== SIDEBAR ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d0b1e 0%, #1a1145 40%, #12082a 100%);
        border-right: 1px solid rgba(139, 92, 246, 0.12);
    }
    section[data-testid="stSidebar"] * {
        color: #c4b5fd !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #e9e0ff !important;
    }

    /* ===== HERO ===== */
    .hero {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 30%, #4c1d95 60%, #5b21b6 100%);
        border-radius: 24px;
        padding: 48px 56px;
        margin-bottom: 36px;
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(139, 92, 246, 0.2);
        box-shadow: 0 8px 32px rgba(91, 33, 182, 0.25), inset 0 1px 0 rgba(255,255,255,0.05);
    }
    .hero::before {
        content: '';
        position: absolute;
        top: -60%;
        right: -15%;
        width: 500px;
        height: 500px;
        background: radial-gradient(circle, rgba(139, 92, 246, 0.2) 0%, transparent 70%);
        border-radius: 50%;
        animation: float 8s ease-in-out infinite;
    }
    .hero::after {
        content: '';
        position: absolute;
        bottom: -40%;
        left: -10%;
        width: 350px;
        height: 350px;
        background: radial-gradient(circle, rgba(236, 72, 153, 0.12) 0%, transparent 70%);
        border-radius: 50%;
        animation: float 6s ease-in-out infinite reverse;
    }
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-20px); }
    }
    .hero-title {
        font-size: 2.8rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0 0 10px 0;
        position: relative;
        z-index: 1;
        letter-spacing: -1px;
        line-height: 1.1;
    }
    .hero-title span {
        background: linear-gradient(135deg, #c084fc, #f472b6, #fb923c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-sub {
        font-size: 1.15rem;
        font-weight: 400;
        color: rgba(255,255,255,0.7);
        margin: 0;
        position: relative;
        z-index: 1;
        max-width: 600px;
    }

    /* ===== METRIC CARDS ===== */
    .metric-row {
        display: flex;
        gap: 16px;
        margin: 28px 0;
    }
    .m-card {
        flex: 1;
        background: linear-gradient(145deg, rgba(30, 27, 75, 0.7) 0%, rgba(15, 12, 41, 0.9) 100%);
        border: 1px solid rgba(139, 92, 246, 0.15);
        border-radius: 20px;
        padding: 28px 24px;
        text-align: center;
        backdrop-filter: blur(12px);
        transition: transform 0.35s cubic-bezier(.4,0,.2,1), box-shadow 0.35s ease;
    }
    .m-card:hover {
        transform: translateY(-6px);
        box-shadow: 0 16px 48px rgba(139, 92, 246, 0.2);
        border-color: rgba(139, 92, 246, 0.35);
    }
    .m-icon {
        font-size: 1.6rem;
        margin-bottom: 6px;
        opacity: 0.9;
    }
    .m-val {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #c084fc, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 6px 0;
        line-height: 1.2;
    }
    .m-label {
        font-size: 0.75rem;
        color: #7c7c9a;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.5px;
    }

    /* ===== GLASS PANEL ===== */
    .glass {
        background: linear-gradient(145deg, rgba(30, 27, 75, 0.4) 0%, rgba(15, 12, 41, 0.6) 100%);
        border: 1px solid rgba(139, 92, 246, 0.1);
        border-radius: 20px;
        padding: 32px;
        margin: 16px 0;
        backdrop-filter: blur(8px);
    }

    /* ===== SECTION TITLE ===== */
    .sec-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: #e0d4fd;
        margin: 0 0 20px 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .sec-title .bar {
        width: 4px;
        height: 24px;
        background: linear-gradient(180deg, #8b5cf6, #ec4899);
        border-radius: 4px;
        display: inline-block;
    }

    /* ===== STATUS PILL ===== */
    .pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 8px 20px;
        border-radius: 24px;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.5px;
    }
    .pill-ok {
        background: rgba(16, 185, 129, 0.12);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.25);
    }
    .pill-err {
        background: rgba(239, 68, 68, 0.12);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.25);
    }

    /* ===== TABS ===== */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: rgba(30, 27, 75, 0.5);
        padding: 6px;
        border-radius: 16px;
        border: 1px solid rgba(139, 92, 246, 0.08);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        padding: 10px 22px;
        font-weight: 600;
        font-size: 0.88rem;
        color: #9ca3af !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #7c3aed, #a855f7) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.4);
    }

    /* ===== BUTTON ===== */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #7c3aed 0%, #a855f7 50%, #ec4899 100%);
        border: none;
        border-radius: 14px;
        padding: 14px 40px;
        font-weight: 700;
        font-size: 1.05rem;
        letter-spacing: 0.5px;
        transition: all 0.4s cubic-bezier(.4,0,.2,1);
        box-shadow: 0 4px 20px rgba(124, 58, 237, 0.45);
        color: white !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 8px 32px rgba(124, 58, 237, 0.65);
    }
    .stButton > button[kind="primary"]:active {
        transform: translateY(0px) scale(0.98);
    }

    /* ===== TEXT AREA ===== */
    .stTextArea textarea {
        background: rgba(30, 27, 75, 0.4) !important;
        border-radius: 16px !important;
        border: 1px solid rgba(139, 92, 246, 0.15) !important;
        color: #e0d4fd !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.95rem !important;
        padding: 18px !important;
        transition: all 0.3s ease !important;
    }
    .stTextArea textarea:focus {
        border-color: #8b5cf6 !important;
        box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.15) !important;
    }
    .stTextArea textarea::placeholder {
        color: #6b6b8a !important;
    }

    /* ===== NUMBER INPUT ===== */
    .stNumberInput input {
        background: rgba(30, 27, 75, 0.4) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(139, 92, 246, 0.15) !important;
        color: #e0d4fd !important;
    }

    /* ===== FOOTER ===== */
    .app-footer {
        text-align: center;
        padding: 32px 0 16px 0;
        margin-top: 56px;
        border-top: 1px solid rgba(139, 92, 246, 0.08);
        color: #4b4b6a;
        font-size: 0.82rem;
    }
    .app-footer strong { color: #8b5cf6; }

    /* ===== HIDE STREAMLIT ELEMENTS ===== */
    .stDeployButton { display: none; }
    div[data-testid="stToolbar"] { display: none; }
</style>
""", unsafe_allow_html=True)

# --- Plotly Theme ---
PLOTLY_LAYOUT = dict(
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    font=dict(family='Plus Jakarta Sans, sans-serif', color='#a5a5c0', size=13),
    margin=dict(l=20, r=20, t=50, b=20),
)
CHART_COLORS = ['#8b5cf6', '#a855f7', '#c084fc', '#ec4899', '#f472b6',
                '#818cf8', '#6366f1', '#f59e0b', '#34d399', '#60a5fa']


# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown("## \U0001F4B0 FinansAI")
    st.caption("Yapay zeka destekli ki\u015fisel finans asistan\u0131n\u0131z.")
    st.markdown("---")

    backend_url = st.text_input(
        "Backend URL",
        value=os.environ.get("BACKEND_URL", "http://localhost:8000"),
        help="FastAPI sunucusunun adresi."
    )

    st.markdown("---")
    st.markdown("**Nas\u0131l Kullan\u0131l\u0131r?**")
    st.markdown("""
1. Harcamalar\u0131n\u0131z\u0131 metin kutusuna yaz\u0131n.
2. Banka SMS'lerini veya notlar\u0131n\u0131z\u0131 kopyalay\u0131n.
3. **Analiz Et** butonuna t\u0131klay\u0131n.
4. AI raporunuzu inceleyin.
    """)

    with st.expander("\U0001F4CB \u00d6rnek Giri\u015f Metni"):
        st.code(
            "Bu ay kira 7500 TL, Migros 1800 TL, Spotify 59 TL, "
            "Netflix 139 TL, benzin 800 TL \u00f6dedim. Ayr\u0131ca sinemaya "
            "2 kez gittim, toplam 350 TL.",
            language="text"
        )

    st.markdown("---")
    st.markdown(
        '<div style="text-align:center; opacity:0.4; font-size:0.72rem;">'
        'Powered by Gemini & Groq</div>',
        unsafe_allow_html=True
    )


# ============================================================
# HERO
# ============================================================
st.markdown("""
<div class="hero">
    <p class="hero-title">Harcamalar\u0131n\u0131z\u0131 <span>AI ile Analiz Edin</span></p>
    <p class="hero-sub">Serbest metin olarak girdi\u011finiz harcamalar\u0131n\u0131z\u0131 yapay zeka ile kategorize edin, 
    riskli kalemleri tespit edin ve ki\u015fiye \u00f6zel tasarruf \u00f6nerileri al\u0131n.</p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# INPUT
# ============================================================
col_in, col_inc = st.columns([3, 1], gap="large")

with col_in:
    user_input = st.text_area(
        "Harcama bilgilerinizi girin",
        placeholder="\u00d6rnek: Bu ay kira 7500 TL, Migros 1800 TL, Spotify 59 TL, Netflix 139 TL, benzin 800 TL \u00f6dedim...",
        height=130,
        label_visibility="collapsed"
    )

with col_inc:
    st.markdown(
        '<p style="font-size:0.82rem; font-weight:600; color:#8b8ba8; margin-bottom:2px;">'
        'Ayl\u0131k Gelir (Opsiyonel)</p>',
        unsafe_allow_html=True
    )
    income = st.number_input(
        "Ayl\u0131k Geliriniz",
        min_value=0.0,
        step=500.0,
        format="%.0f",
        help="B\u00fct\u00e7e analizi (%50/%30/%20 kural\u0131) i\u00e7in gelirinizi girin.",
        label_visibility="collapsed"
    )

_, btn_col, _ = st.columns([1.2, 1, 1.2])
with btn_col:
    analyze_clicked = st.button("\U0001F50D  Analiz Et", type="primary", use_container_width=True)


# ============================================================
# API / DIRECT LOGIC
# ============================================================
def call_api(text: str, url: str) -> dict:
    if not url or url.lower() == "direct" or url == "http://localhost:8000":
        # Streamlit Cloud'da backend olmadan direkt çalistir
        try:
            from backend.agent import FinanceAgent
            agent = FinanceAgent()
            return agent.analyze(text)
        except Exception as e:
            return {"status": "error", "message": f"Dahili Hata: {str(e)}"}
    
    try:
        resp = requests.post(f"{url}/analyze", json={"user_input": text}, timeout=120)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError:
        try:
            detail = resp.json().get("detail", "Bilinmeyen hata")
        except Exception:
            detail = "Sunucu hatas\u0131"
        return {"status": "error", "message": f"API Hatas\u0131: {detail}"}
    except requests.exceptions.RequestException as e:
        return {"status": "error", "message": f"Ba\u011flant\u0131 Hatas\u0131: {e}"}


def call_budget_api(inc: float, text: str, url: str) -> dict:
    if not url or url.lower() == "direct" or url == "http://localhost:8000":
        # Streamlit Cloud'da backend olmadan direkt çalistir
        try:
            from backend.agent import FinanceAgent
            agent = FinanceAgent()
            return agent.analyze_budget(inc, text)
        except Exception as e:
            return {"status": "error", "message": f"Dahili Hata: {str(e)}"}

    try:
        resp = requests.post(
            f"{url}/budget-analysis",
            json={"income": inc, "user_input": text},
            timeout=120
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError:
        try:
            detail = resp.json().get("detail", "Bilinmeyen hata")
        except Exception:
            detail = "Sunucu hatas\u0131"
        return {"status": "error", "message": f"API Hatas\u0131: {detail}"}
    except requests.exceptions.RequestException as e:
        return {"status": "error", "message": f"Ba\u011flant\u0131 Hatas\u0131: {e}"}


def compute_total(data: dict) -> float:
    return sum(v for v in data.values() if isinstance(v, (int, float)))


# ============================================================
# ANALYSIS
# ============================================================
if analyze_clicked:
    if len(user_input) < 10:
        st.warning("L\u00fctfen daha detayl\u0131 bir harcama metni girin (en az 10 karakter).")
    else:
        with st.spinner("Yapay zeka analiz yap\u0131yor\u2026 Bu i\u015flem birka\u00e7 saniye s\u00fcrebilir."):
            result = call_api(user_input, backend_url.rstrip("/"))
            budget_result = None
            if income > 0:
                budget_result = call_budget_api(income, user_input, backend_url.rstrip("/"))

        if result.get("status") == "success":
            # --- Pill ---
            st.markdown(
                '<div class="pill pill-ok">\u2714\ufe0f  Analiz ba\u015far\u0131yla tamamland\u0131</div>',
                unsafe_allow_html=True
            )
            st.markdown("")

            # --- Metrics ---
            chart_data = result.get("chart_data", {})
            health_score = chart_data.pop("health_score", 50) if chart_data else 50
            total = compute_total(chart_data)
            cat_count = len(chart_data)

            score_clr = "#f87171" if health_score < 40 else "#fbbf24" if health_score < 70 else "#34d399"

            ratio_html = ""
            if income > 0:
                ratio = (total / income) * 100 if income else 0
                r_clr = "#f87171" if ratio > 100 else "#fbbf24" if ratio > 80 else "#34d399"
                ratio_html = f"""
                <div class="m-card">
                    <div class="m-icon">\U0001F4C8</div>
                    <div class="m-val" style="background:none;-webkit-text-fill-color:{r_clr};">%{ratio:.0f}</div>
                    <div class="m-label">Gelire Oran</div>
                </div>"""
            else:
                ratio_html = """
                <div class="m-card">
                    <div class="m-icon">\U0001F4C8</div>
                    <div class="m-val" style="font-size:1.2rem;background:none;-webkit-text-fill-color:#6b6b8a;">--</div>
                    <div class="m-label">Gelire Oran</div>
                </div>"""

            st.markdown(f"""
            <div class="metric-row">
                <div class="m-card">
                    <div class="m-icon">\U0001F4B3</div>
                    <div class="m-val">{total:,.0f} TL</div>
                    <div class="m-label">Toplam Harcama</div>
                </div>
                <div class="m-card">
                    <div class="m-icon">\U0001F4C2</div>
                    <div class="m-val">{cat_count}</div>
                    <div class="m-label">Kategori</div>
                </div>
                <div class="m-card">
                    <div class="m-icon">\u2764\ufe0f</div>
                    <div class="m-val" style="background:none;-webkit-text-fill-color:{score_clr};">{health_score}/100</div>
                    <div class="m-label">Sa\u011fl\u0131k Skoru</div>
                </div>
                {ratio_html}
            </div>
            """, unsafe_allow_html=True)

            # --- Tabs ---
            tab_labels = [
                "\U0001F4CB Harcama Listesi",
                "\U0001F5C2\ufe0f Kategoriler",
                "\U0001F4CA Grafikler",
                "\U0001F50D Analiz",
                "\U0001F4A1 \u00d6neriler",
            ]
            if budget_result and budget_result.get("status") == "success":
                tab_labels.append("\U0001F4BC B\u00fct\u00e7e Analizi")

            tabs = st.tabs(tab_labels)

            # Tab 1 - Harcama Listesi
            with tabs[0]:
                st.markdown(
                    '<div class="sec-title"><span class="bar"></span>Ay\u0131klanan Harcamalar</div>',
                    unsafe_allow_html=True
                )
                st.markdown('<div class="glass">', unsafe_allow_html=True)
                st.markdown(result.get("extracted_expenses", "").replace("\n", "  \n"))
                st.markdown('</div>', unsafe_allow_html=True)

            # Tab 2 - Kategoriler
            with tabs[1]:
                st.markdown(
                    '<div class="sec-title"><span class="bar"></span>Kategorize Edilmi\u015f Harcamalar</div>',
                    unsafe_allow_html=True
                )
                st.markdown('<div class="glass">', unsafe_allow_html=True)
                st.markdown(result.get("categorized_expenses", "").replace("\n", "  \n"))
                st.markdown('</div>', unsafe_allow_html=True)

            # Tab 3 - Grafikler
            with tabs[2]:
                if chart_data:
                    st.markdown(
                        '<div class="sec-title"><span class="bar"></span>Harcama Grafikleri</div>',
                        unsafe_allow_html=True
                    )

                    # Gauge
                    fig_gauge = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=health_score,
                        title={'text': "Harcama Sa\u011fl\u0131k Skoru", 'font': {'size': 16, 'family': 'Plus Jakarta Sans'}},
                        number={'font': {'size': 52, 'color': score_clr, 'family': 'Plus Jakarta Sans'}},
                        gauge={
                            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': '#333'},
                            'bar': {'color': score_clr, 'thickness': 0.25},
                            'bgcolor': 'rgba(0,0,0,0)',
                            'borderwidth': 0,
                            'steps': [
                                {'range': [0, 40], 'color': 'rgba(248,113,113,0.1)'},
                                {'range': [40, 70], 'color': 'rgba(251,191,36,0.1)'},
                                {'range': [70, 100], 'color': 'rgba(52,211,153,0.1)'}
                            ],
                            'threshold': {
                                'line': {'color': score_clr, 'width': 3},
                                'thickness': 0.8,
                                'value': health_score
                            }
                        }
                    ))
                    fig_gauge.update_layout(**PLOTLY_LAYOUT, height=280)
                    st.plotly_chart(fig_gauge, use_container_width=True)

                    categories = list(chart_data.keys())
                    values = list(chart_data.values())

                    c1, c2 = st.columns(2)

                    with c1:
                        fig_pie = px.pie(
                            names=categories, values=values,
                            title="Harcama Da\u011f\u0131l\u0131m\u0131",
                            hole=0.5,
                            color_discrete_sequence=CHART_COLORS
                        )
                        fig_pie.update_traces(
                            textposition='inside',
                            textinfo='percent+label',
                            textfont_size=11,
                            marker=dict(line=dict(color='#0a0a0f', width=2))
                        )
                        fig_pie.update_layout(**PLOTLY_LAYOUT, height=380, showlegend=False)
                        st.plotly_chart(fig_pie, use_container_width=True)

                    with c2:
                        s = dict(sorted(chart_data.items(), key=lambda x: x[1], reverse=True))
                        t_cats = list(s.keys())[:6]
                        t_vals = list(s.values())[:6]

                        fig_bar = go.Figure(go.Bar(
                            y=t_cats,
                            x=t_vals,
                            orientation='h',
                            marker=dict(
                                color=t_vals,
                                colorscale=[[0, '#8b5cf6'], [1, '#ec4899']],
                                cornerradius=6,
                            ),
                            text=[f"{v:,.0f} TL" for v in t_vals],
                            textposition='outside',
                            textfont=dict(color='#a5a5c0', size=12),
                        ))
                        fig_bar.update_layout(
                            **PLOTLY_LAYOUT,
                            title="En Y\u00fcksek Harcama Kalemleri",
                            height=380,
                            yaxis=dict(autorange="reversed", gridcolor='rgba(139,92,246,0.05)'),
                            xaxis=dict(
                                title="Tutar (TL)",
                                gridcolor='rgba(139,92,246,0.05)',
                                zeroline=False,
                            ),
                        )
                        st.plotly_chart(fig_bar, use_container_width=True)
                else:
                    st.info("Grafik verisi olu\u015fturulamad\u0131. Harcama metnini daha detayl\u0131 girmeyi deneyin.")

            # Tab 4 - Analiz
            with tabs[3]:
                st.markdown(
                    '<div class="sec-title"><span class="bar"></span>Detayl\u0131 Analiz</div>',
                    unsafe_allow_html=True
                )
                st.markdown('<div class="glass">', unsafe_allow_html=True)
                st.markdown(result.get("analysis", ""))
                st.markdown('</div>', unsafe_allow_html=True)

            # Tab 5 - \u00d6neriler
            with tabs[4]:
                st.markdown(
                    '<div class="sec-title"><span class="bar"></span>Tasarruf \u00d6nerileri</div>',
                    unsafe_allow_html=True
                )
                st.markdown('<div class="glass">', unsafe_allow_html=True)
                st.markdown(result.get("suggestions", ""))
                st.markdown('</div>', unsafe_allow_html=True)

            # Tab 6 - B\u00fct\u00e7e Analizi
            if budget_result and budget_result.get("status") == "success":
                with tabs[5]:
                    st.markdown(
                        '<div class="sec-title"><span class="bar"></span>50/30/20 B\u00fct\u00e7e Analizi</div>',
                        unsafe_allow_html=True
                    )
                    st.markdown('<div class="glass">', unsafe_allow_html=True)
                    st.markdown(budget_result.get("budget_analysis", ""))
                    st.markdown('</div>', unsafe_allow_html=True)

        else:
            st.markdown(
                '<div class="pill pill-err">\u274c  Hata olu\u015ftu</div>',
                unsafe_allow_html=True
            )
            st.error(result.get("message", "Bilinmeyen bir hata olu\u015ftu."))


# ============================================================
# FOOTER
# ============================================================
st.markdown("""
<div class="app-footer">
    <strong>FinansAI</strong> &mdash; Google <strong>Gemini</strong> & <strong>Groq</strong> ile \u00e7al\u0131\u015f\u0131r
</div>
""", unsafe_allow_html=True)
