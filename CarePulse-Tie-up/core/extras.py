import json
import math
import os
from datetime import datetime, timezone

HISTORY_FILE = "dispatch_history.json"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 2)


def estimate_eta_min(distance_km: float, speed_kmph: float = 38.0) -> int:
    return max(2, int(math.ceil((distance_km / speed_kmph) * 60)))


def build_family_sos_text(payload: dict) -> str:
    return (
        f"SOS CarePulse Tie-Up: {payload.get('patient_name')} (ID: {payload.get('agreement_id')}) "
        f"at {payload.get('address')} ({payload.get('city')}). "
        f"Hospital: {payload.get('hospital')} | Driver: {payload.get('driver')} | "
        f"Map: {payload.get('maps_url')}"
    )


def append_audit_log(event: str, payload: dict) -> None:
    history = load_audit_log()
    history.append(
        {
            "ts": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "agreement_id": payload.get("agreement_id"),
            "patient": payload.get("patient_name"),
            "hospital": payload.get("hospital"),
            "driver": payload.get("driver"),
            "driver_status": payload.get("driver_status"),
            "hospital_status": payload.get("hospital_status"),
        }
    )
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history[-30:], f, indent=2)


def load_audit_log() -> list:
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []
