import streamlit as st

HOSPITAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

/* Force light clinical text colors everywhere so nothing hides in dark mode */
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMarkdownContainer"],
p, span, label, div, h1, h2, h3, h4, h5, h6, li {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: #064e3b !important;
}

code, .mono {
    font-family: 'JetBrains Mono', monospace !important;
    color: #065f46 !important;
    background: #d1fae5 !important;
    padding: 2px 6px;
    border-radius: 6px;
}

/* Hospital Green Soft Clinical Background */
.stApp {
    background:
        radial-gradient(circle at 50% 45%, rgba(16, 185, 129, 0.14), transparent 55%),
        linear-gradient(180deg, #ecfdf5 0%, #d1fae5 50%, #e6f7f1 100%) !important;
    background-attachment: fixed !important;
}

/* Center Hospital Plus (+) Watermark */
.stApp::before {
    content: "✚";
    position: fixed;
    top: 52%;
    left: 50%;
    transform: translate(-50%, -50%);
    font-size: 340px;
    font-weight: 800;
    color: rgba(5, 150, 105, 0.09);
    pointer-events: none;
    z-index: 0;
    line-height: 1;
}

.block-container {
    position: relative;
    z-index: 1;
    padding-top: 1.1rem;
    padding-bottom: 2.5rem;
}

/* Top Hospital Command Banner */
.hud-banner {
    background: linear-gradient(125deg, #065f46 0%, #047857 55%, #059669 100%) !important;
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 14px;
    box-shadow: 0 10px 26px rgba(6, 95, 70, 0.24);
    border: 2px solid #34d399;
}
.hud-banner, .hud-banner * {
    color: #ffffff !important;
}
.hud-title {
    font-size: 1.7rem;
    font-weight: 800;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 10px;
}
.hud-sub {
    color: #d1fae5 !important;
    font-size: 0.92rem;
    margin-top: 4px;
}
.pill-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 12px;
}
.pill {
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.18) !important;
    border: 1px solid rgba(255, 255, 255, 0.35);
    color: #ffffff !important;
}
.pill-crit { background: #dc2626 !important; border-color: #fecaca !important; }
.pill-ok   { background: #15803d !important; border-color: #bbf7d0 !important; }
.pill-warn { background: #d97706 !important; border-color: #fde68a !important; }

/* 4-Step Pipeline Boxes */
.step-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin: 10px 0 18px 0;
}
.step-box {
    background: rgba(255, 255, 255, 0.92) !important;
    border: 1px solid #6ee7b7;
    border-left: 5px solid #059669;
    border-radius: 12px;
    padding: 12px 14px;
    box-shadow: 0 4px 12px rgba(6, 95, 70, 0.08);
}
.step-box b {
    color: #064e3b !important;
    font-size: 0.95rem;
}
.step-box span {
    color: #047857 !important;
    font-size: 0.82rem;
    font-weight: 600;
}
.step-done {
    border-left-color: #16a34a !important;
    background: #dcfce7 !important;
}
.step-active {
    border-left-color: #dc2626 !important;
    background: #fee2e2 !important;
}
.step-active b {
    color: #991b1b !important;
}

/* Sidebar & Buttons readability */
section[data-testid="stSidebar"] {
    background: #f0fdf4 !important;
    border-right: 1px solid #a7f3d0;
}
.stButton > button {
    border-radius: 10px !important;
    font-weight: 700 !important;
}
.stButton > button[kind="primary"] {
    background: #059669 !important;
    border-color: #047857 !important;
    color: #ffffff !important;
}
.stButton > button[kind="primary"] * {
    color: #ffffff !important;
}
</style>
"""


def inject_hud_theme() -> None:
    st.markdown(HOSPITAL_CSS, unsafe_allow_html=True)


def render_command_banner(agreement_id: str, city: str, hospital: str, driver_status: str, hosp_status: str) -> None:
    d_cls = "pill-ok" if driver_status == "ACCEPTED_EN_ROUTE" else ("pill-crit" if driver_status == "RINGING_DRIVER" else "pill-warn")
    h_cls = "pill-ok" if hosp_status == "ER_PREPARED" else ("pill-crit" if hosp_status == "ALERT_RINGING" else "pill-warn")
    st.markdown(
        f"""
        <div class="hud-banner">
            <div class="hud-title">✚ CarePulse Tie-Up <span style="font-size:0.9rem;opacity:0.9;">| HOSPITAL EMERGENCY GRID</span></div>
            <div class="hud-sub">Clinical Emergency Dispatch • Patient Cooldown Voice • Privacy GPS Lock • ER Readiness</div>
            <div class="pill-row">
                <span class="pill">ID: {agreement_id}</span>
                <span class="pill">Zone: {city}</span>
                <span class="pill">Tie-Up: {hospital}</span>
                <span class="pill {d_cls}">Driver: {driver_status}</span>
                <span class="pill {h_cls}">Hospital: {hosp_status}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_pipeline(has_dispatch: bool, driver_status: str, hosp_status: str) -> None:
    s1 = "step-done" if has_dispatch else ""
    s2 = "step-done" if driver_status == "ACCEPTED_EN_ROUTE" else ("step-active" if has_dispatch else "")
    s3 = "step-done" if driver_status == "ACCEPTED_EN_ROUTE" else ""
    s4 = "step-done" if hosp_status == "ER_PREPARED" else ("step-active" if hosp_status == "ALERT_RINGING" else "")
    st.markdown(
        f"""
        <div class="step-grid">
            <div class="step-box {s1}"><b>01. Tie-Up Alert</b><br><span>Patient + Voice</span></div>
            <div class="step-box {s2}"><b>02. Driver Siren</b><br><span>32s Ring / Ack</span></div>
            <div class="step-box {s3}"><b>03. GPS Unlock</b><br><span>Post-Accept Only</span></div>
            <div class="step-box {s4}"><b>04. ER Readiness</b><br><span>Hospital Desk</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
