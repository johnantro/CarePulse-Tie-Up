from core.extras import append_audit_log, build_sos_message
from datetime import datetime, timezone
import streamlit as st
from core.dispatch_store import save_dispatch
from core.extras import append_audit_log, build_family_sos_text, estimate_eta_min, haversine_km
from core.triage import (
    COOLDOWN_STEPS,
    build_driver_brief,
    build_full_patient_script,
    build_legacy_opening,
    triage_symptoms,
)
from core.voice_engine import play_voice_guide


def render_patient_view(hospitals_db: dict, agreements_db: dict, api_key: str, voice_id: str) -> None:
    st.header("Patient Point of View — Manual Location, Tie-Up & Cooldown Voice")

    agreement_id = st.selectbox("Saved Agreement ID", list(agreements_db.keys()) + ["CUSTOM"])
    preset = agreements_db.get(agreement_id, {})

    city_options = list(hospitals_db.keys())
    default_city_idx = city_options.index(preset["default_city"]) if preset.get("default_city") in city_options else 0
    city = st.selectbox("Select Area / City", city_options, index=default_city_idx)

    near_list = hospitals_db[city]
    chosen_name = st.selectbox("Nearby Tie-Up Hospitals", [h["name"] for h in near_list])
    chosen = next(h for h in near_list if h["name"] == chosen_name)

    st.subheader("Manually Select Pickup Location")
    address = st.text_input("Address / Landmark", value=f"Near Main Bus Stand, {city}")
    c1, c2 = st.columns(2)
    lat = c1.number_input("Patient Latitude (Manual)", value=float(chosen["lat"]), format="%.4f")
    lon = c2.number_input("Patient Longitude (Manual)", value=float(chosen["lon"]), format="%.4f")
    st.map([{"lat": lat, "lon": lon}])

    patient_name = st.text_input("Patient Name", value=preset.get("patient_name", "Karthik S"))
    blood_group = st.text_input("Blood Group", value=preset.get("blood_group", "O+"))
    symptoms = st.text_input("Symptoms", value="Sudden chest pain and sweating")
    lang = st.selectbox("Patient Voice Language", ["Tamil", "English"])

    dist_km = haversine_km(lat, lon, chosen["lat"], chosen["lon"])
    eta_min = estimate_eta_min(dist_km)
    m1, m2, m3 = st.columns(3)
    m1.metric("Distance to Tie-Up", f"{dist_km} km")
    m2.metric("Est. ETA", f"{eta_min} min")
    m3.metric("Blood Group", blood_group)

    opening_line = build_legacy_opening(chosen["name"], chosen["driver"], lang)
    cooldown_script = " ".join(COOLDOWN_STEPS[lang])
    full_script = build_full_patient_script(chosen["name"], chosen["driver"], lang)

    if st.button("SEND EMERGENCY TO DRIVER & HOSPITAL", type="primary", use_container_width=True):
        risk = triage_symptoms(symptoms)
        maps_url = f"https://maps.google.com/?q={lat},{lon}"
        driver_brief = build_driver_brief(patient_name, agreement_id, chosen["name"], risk, lang)

        payload = {
            "time": datetime.now(timezone.utc).isoformat(),
            "city": city,
            "address": address,
            "agreement_id": agreement_id,
            "patient_name": patient_name,
            "blood_group": blood_group,
            "symptoms": symptoms,
            "risk": risk,
            "hospital": chosen["name"],
            "hospital_lat": chosen["lat"],
            "hospital_lon": chosen["lon"],
            "driver": chosen["driver"],
            "lat": lat,
            "lon": lon,
            "maps_url": maps_url,
            "lang": lang,
            "opening_line": opening_line,
            "cooldown_script": cooldown_script,
            "full_patient_script": full_script,
            "driver_brief": driver_brief,
            "driver_status": "RINGING_DRIVER",
            "hospital_status": "ALERT_RINGING",
            "er_checklist": {"icu_bed": False, "blood_bank": False, "trauma_team": False},
        }
        save_dispatch(payload)
        append_audit_log("DISPATCH_SENT", payload)

        st.success("Alert sent! Exact GPS stays locked until the driver accepts.")
        st.code(build_family_sos_text(payload), language="text")
        play_voice_guide(full_script, lang, api_key, voice_id)

    st.subheader("Patient AI Voice Script (Old Dialogue First -> Cooldown Next)")
    st.markdown(f"**Opening (Old Dialogue):** {opening_line}")
    for step in COOLDOWN_STEPS[lang]:
        st.write(step)

    a1, a2 = st.columns(2)
    if a1.button("Play Old + Cooldown Voice"):
        play_voice_guide(full_script, lang, api_key, voice_id)
    selected_step = st.selectbox("Or Speak Single Step", COOLDOWN_STEPS[lang])
    if a2.button("Speak Selected Step"):
        play_voice_guide(selected_step, lang, api_key, voice_id)
