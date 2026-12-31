import streamlit as st
from core.dispatch_store import save_dispatch
from core.extras import append_audit_log, estimate_eta_min, haversine_km
from core.voice_engine import make_siren_wav, play_voice_guide


def render_driver_view(dispatch: dict, hospitals_db: dict, api_key: str, voice_id: str) -> None:
    st.header("Ambulance Driver Point of View — Incoming Call & AI Voice")
    if not dispatch:
        st.info("No active emergency yet. Trigger one from Patient View.")
        return

    status = dispatch.get("driver_status", "RINGING_DRIVER")
    lang = dispatch.get("lang", "Tamil")
    driver_brief = dispatch.get("driver_brief", f"Incoming patient {dispatch.get('patient_name')}.")
    full_script = dispatch.get("full_patient_script") or (
        f"{dispatch.get('opening_line', '')} {dispatch.get('cooldown_script', '')}".strip()
    )

    st.markdown(f"**Patient:** {dispatch.get('patient_name')} | **Agreement ID:** `{dispatch.get('agreement_id')}`")
    st.markdown(f"**Tie-Up Destination:** {dispatch.get('hospital')} | **Driver:** `{dispatch.get('driver')}`")

    st.subheader("Ambulance AI Voice Briefing")
    st.info(driver_brief)
    b1, b2 = st.columns(2)
    if b1.button("Speak Driver Briefing", type="primary"):
        play_voice_guide(driver_brief, lang, api_key, voice_id)
    if full_script and b2.button("Hear Patient Old + Cooldown Voice"):
        play_voice_guide(full_script, lang, api_key, voice_id)

    if status == "RINGING_DRIVER":
        st.error("INCOMING EMERGENCY RING (32s SIREN) — RINGING_DRIVER")
        st.audio(make_siren_wav(32.0, 920.0), format="audio/wav", autoplay=True, loop=True)
        st.warning("Exact patient location is LOCKED. Accept to reveal pickup GPS.")

        c1, c2 = st.columns(2)
        if c1.button("ACCEPT DISPATCH & UNLOCK LOCATION", type="primary"):
            dispatch["driver_status"] = "ACCEPTED_EN_ROUTE"
            save_dispatch(dispatch)
            append_audit_log("DRIVER_ACCEPTED_GPS_UNLOCKED", dispatch)
            st.rerun()

        city = dispatch.get("city", "Salem")
        fallbacks = [h for h in hospitals_db.get(city, []) if "108" in h["name"]]
        if fallbacks and c2.button("Reroute to 108 Fallback"):
            fb = fallbacks[0]
            dispatch["hospital"] = fb["name"]
            dispatch["driver"] = fb["driver"]
            save_dispatch(dispatch)
            append_audit_log("REROUTED_108_FALLBACK", dispatch)
            st.rerun()
    else:
        lat, lon = float(dispatch["lat"]), float(dispatch["lon"])
        h_lat = float(dispatch.get("hospital_lat", lat))
        h_lon = float(dispatch.get("hospital_lon", lon))
        dist_km = haversine_km(lat, lon, h_lat, h_lon)
        eta = estimate_eta_min(dist_km)

        st.success(f"{status} — Siren Stopped & Location Unlocked")
        m1, m2, m3 = st.columns(3)
        m1.metric("Distance", f"{dist_km} km")
        m2.metric("ETA", f"{eta} min")
        m3.metric("GPS Lock", "UNLOCKED")

        st.markdown(f"**Manual Pickup Address:** {dispatch.get('address')}")
        st.markdown(f"**Exact GPS:** `{lat}, {lon}` ({dispatch.get('city')})")
        st.map([{"lat": lat, "lon": lon}])
        st.link_button("Open Pickup Route in Google Maps", dispatch["maps_url"])

        if st.button("RE-TRIGGER RING"):
            dispatch["driver_status"] = "RINGING_DRIVER"
            save_dispatch(dispatch)
            st.rerun()
