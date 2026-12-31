import json
import os
import streamlit as st
from core.dispatch_store import load_dispatch
from ui.driver_view import render_driver_view
from ui.hospital_view import render_hospital_view
from ui.patient_view import render_patient_view
from ui.theme import inject_hud_theme, render_command_banner, render_pipeline

st.set_page_config(page_title="CarePulse Tie-Up", page_icon="🚑", layout="wide")
inject_hud_theme()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "config", "hospitals.json"), "r", encoding="utf-8") as f:
    hospitals_db = json.load(f)
with open(os.path.join(BASE_DIR, "memory", "agreements.json"), "r", encoding="utf-8") as f:
    agreements_db = json.load(f)

with st.sidebar:
    st.header("AI Voice Settings")
    api_key = st.text_input("ElevenLabs API Key", type="password", value=os.getenv("ELEVENLABS_API_KEY", ""))
    voice_id = st.text_input("ElevenLabs Voice ID", value=os.getenv("ELEVENLABS_VOICE_ID", ""))
    st.caption("Empty keys automatically use browser SpeechSynthesis.")

dispatch = load_dispatch()

render_command_banner(
    agreement_id=dispatch.get("agreement_id", "AGR-2027-09"),
    city=dispatch.get("city", "Salem"),
    hospital=dispatch.get("hospital", "Tie-Up Pending"),
    driver_status=dispatch.get("driver_status", "STANDBY"),
    hosp_status=dispatch.get("hospital_status", "STANDBY"),
)
render_pipeline(
    has_dispatch=bool(dispatch),
    driver_status=dispatch.get("driver_status", "STANDBY"),
    hosp_status=dispatch.get("hospital_status", "STANDBY"),
)

query_role = st.query_params.get("role", "patient").lower()
roles = ["Patient View", "Ambulance Driver View", "Hospital Desk View"]
default_idx = 1 if query_role == "driver" else (2 if query_role == "hospital" else 0)

view_mode = st.radio(
    "Select Point of View (?role=patient, ?role=driver, ?role=hospital)",
    roles,
    index=default_idx,
    horizontal=True,
)

if view_mode == "Patient View":
    render_patient_view(hospitals_db, agreements_db, api_key, voice_id)
elif view_mode == "Ambulance Driver View":
    render_driver_view(dispatch, hospitals_db, api_key, voice_id)
else:
    render_hospital_view(dispatch)
