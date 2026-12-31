# CarePulse Tie-Up (KAIROS 2027)

Agreement-linked emergency dispatch and calm-cooldown command console built with **Streamlit**, modular HUD views, **ElevenLabs TTS** (with browser `SpeechSynthesis` fallback), **privacy-locked GPS reveal after driver acceptance**, **108 fallback rerouting**, **Hospital ER readiness checklists**, and **audit logging**.

---

## Key Highlights

- **Three Dedicated Points of View**: Separate operational screens for **Patient**, **Ambulance Driver**, and **Hospital Desk** (accessible via query parameters or radio toggle).
- **Privacy-First GPS Unlock**: Exact pickup coordinates stay locked while the driver siren rings; accepting the dispatch unlocks GPS, distance, ETA, and Google Maps routing.
- **Layered AI Voice Flow**: Plays the legacy reassurance dialogue first, followed by 4-step cooldown guidance (breathing, posture, safety, readiness), with driver voice briefing support.
- **Hospital Readiness & Fallback**: ER readiness toggles (ICU bed, blood bank, trauma team), 1-click 108 fallback rerouting, family SOS draft, and JSON audit history.
- **HUD Command Grid**: Custom CSS command banner, 4-stage dispatch pipeline, and optional gradient/radar or image-based backgrounds.

---

## Project Structure

```text
carepulse-tieup/
├── app.py                  # Entry point, HUD theme, role routing
├── requirements.txt
├── .gitignore
├── README.md
├── assets/                 # Optional background imagery (e.g., bg_hud.jpg)
├── config/
│   └── hospitals.json      # City tie-up hospitals, drivers, 108 fallbacks
├── core/
│   ├── __init__.py
│   ├── triage.py           # Risk triage + legacy & cooldown voice scripts
│   ├── dispatch_store.py   # Read/write active_dispatch.json
│   ├── voice_engine.py     # 32s siren WAV + ElevenLabs TTS + browser fallback
│   └── extras.py           # Haversine ETA, SOS text, audit log history
├── ui/
│   ├── __init__.py
│   ├── theme.py            # HUD CSS, command banner, 4-step pipeline
│   ├── patient_view.py     # Manual location, tie-up, voice controls
│   ├── driver_view.py      # 32s siren, accept/unlock, 108 reroute
│   └── hospital_view.py    # ER alarm, readiness checklist, audit table
└── memory/
    └── agreements.json     # Demo patient agreements

