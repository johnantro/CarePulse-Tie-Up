import streamlit as st

HUD_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
}
code, .mono {
    font-family: 'JetBrains Mono', monospace;
}
.block-container {
    padding-top: 1.0rem;
    padding-bottom: 2.5rem;
}
.hud-banner {
    background: linear-gradient(120deg, #0b1324 0%, #162238 55%, #2a111a 100%);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 16px;
    padding: 18px 22px;
    margin-bottom: 14px;
    box-shadow: 0 12px 30px rgba(0,0,0,0.35);
}
.hud-title {
    font-size: 1.65rem;
    font-weight: 700;
    margin: 0;
}
.hud-sub {
    color: #9fb3c8;
    font-size: 0.9rem;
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
    font-weight: 600;
    border: 1px solid rgba(255,255,255,0.16);
    background: rgba(255,255,255,0.06);
}
.pill-crit { background: rgba(239,68,68,0.22); border-color: #ef4444; color: #fecaca; }
.pill-ok   { background: rgba(34,197,94,0.2);  border-color: #22c55e; color: #bbf7d0; }
.pill-warn { background: rgba(245,158,11,0.2); border-color: #f59e0b; color: #fde68a; }

.step-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin: 10px 0 18px 0;
}
.step-box {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 12px;
}
.step-done { border-color: #22c55e; box-shadow: inset 0 0 0 1px rgba(34,197,94,0.35); }
.step-active { border-color: #ef4444; box-shadow: inset 0 0 0 1px rgba(239,68,68,0.45); }
</style>
"""


def inject_hud_theme() -> None:
    st.markdown(HUD_CSS, unsafe_allow_html=True)


def render_command_banner(agreement_id: str, city: str, hospital: str, driver_status: str, hosp_status: str) -> None:
    d_cls = "pill-ok" if driver_status == "ACCEPTED_EN_ROUTE" else ("pill-crit" if driver_status == "RINGING_DRIVER" else "pill-warn")
    h_cls = "pill-ok" if hosp_status == "ER_PREPARED" else ("pill-crit" if hosp_status == "ALERT_RINGING" else "pill-warn")
    st.markdown(
        f"""
        <div class="hud-banner">
            <div class="hud-title">CarePulse Tie-Up <span class="mono" style="font-size:0.92rem;color:#38bdf8;">// COMMAND GRID</span></div>
            <div class="hud-sub">Agreement-Linked Dispatch • Old-to-Cooldown Voice • Privacy GPS Lock • ER Readiness</div>
            <div class="pill-row">
                <span class="pill mono">ID: {agreement_id}</span>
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
            <div class="step-box {s1}"><b>01. Tie-Up Alert</b><br><span style="color:#94a3b8;font-size:0.82rem;">Patient + Voice</span></div>
            <div class="step-box {s2}"><b>02. Driver Siren</b><br><span style="color:#94a3b8;font-size:0.82rem;">32s Ring / Ack</span></div>
            <div class="step-box {s3}"><b>03. GPS Unlock</b><br><span style="color:#94a3b8;font-size:0.82rem;">Post-Accept Only</span></div>
            <div class="step-box {s4}"><b>04. ER Readiness</b><br><span style="color:#94a3b8;font-size:0.82rem;">Hospital Desk</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
