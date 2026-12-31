import streamlit as st
from core.dispatch_store import save_dispatch
from core.extras import append_audit_log, load_audit_log
from core.voice_engine import make_siren_wav


def render_hospital_view(dispatch: dict) -> None:
    st.header("Hospital Desk Point of View — Agreement ER Alert")
    if not dispatch:
        st.info("No incoming agreement emergency yet. Trigger one from Patient View.")
        return

    h_status = dispatch.get("hospital_status", "ALERT_RINGING")
    if h_status == "ALERT_RINGING":
        st.error("AGREEMENT ER ALARM ACTIVE (32s TONE) — ALERT_RINGING")
        st.audio(make_siren_wav(32.0, 740.0), format="audio/wav", autoplay=True, loop=True)
    else:
        st.success(f"{h_status} — ER Team Ready")

    st.markdown(f"**Agreement ID:** `{dispatch.get('agreement_id')}` | **Hospital:** {dispatch.get('hospital')}")
    st.markdown(f"**Incoming Patient:** {dispatch.get('patient_name')} ({dispatch.get('blood_group', 'O+')})")
    st.markdown(f"**Pickup Address:** {dispatch.get('address')} (`{dispatch.get('lat')}, {dispatch.get('lon')}`)")
    st.link_button("View Patient Location on Map", dispatch["maps_url"])

    st.subheader("ER Readiness Checklist")
    checklist = dispatch.get("er_checklist", {})
    icu = st.checkbox("ICU / Resuscitation Bed Ready", value=bool(checklist.get("icu_bed", False)))
    blood = st.checkbox("Blood Bank Cross-Match Reserved", value=bool(checklist.get("blood_bank", False)))
    trauma = st.checkbox("Trauma Team Notified", value=bool(checklist.get("trauma_team", False)))
    dispatch["er_checklist"] = {"icu_bed": icu, "blood_bank": blood, "trauma_team": trauma}

    c1, c2 = st.columns(2)
    if c1.button("PREPARE ER & STOP ALARM", type="primary"):
        dispatch["hospital_status"] = "ER_PREPARED"
        save_dispatch(dispatch)
        append_audit_log("HOSPITAL_ER_PREPARED", dispatch)
        st.rerun()
    if c2.button("RING HOSPITAL ALARM AGAIN"):
        dispatch["hospital_status"] = "ALERT_RINGING"
        save_dispatch(dispatch)
        st.rerun()

    st.subheader("Dispatch Audit Log (History)")
    logs = load_audit_log()
    if logs:
        st.dataframe(logs, use_container_width=True)
