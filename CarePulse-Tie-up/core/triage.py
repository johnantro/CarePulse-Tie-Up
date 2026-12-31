CRITICAL_TERMS = [
    "chest pain",
    "breathing",
    "shortness of breath",
    "faint",
    "stroke",
    "bleeding",
    "unconscious",
]

COOLDOWN_STEPS = {
    "Tamil": [
        "1. சுவாசம்: 4 வினாடி உள்ளிழுத்து, 4 வினாடி மெதுவாக விடுங்கள்.",
        "2. நிலை: நிமிர்ந்து உட்காருங்கள்; இறுக்கமான உடையைத் தளர்த்துங்கள்.",
        "3. பாதுகாப்பு: தனியாக நடக்க வேண்டாம்; அருகில் உள்ளவரிடம் சொல்லுங்கள்.",
        "4. தயார்: Agreement ID, Aadhaar/ID மற்றும் மருந்துப் பட்டியலை கையில் வையுங்கள்.",
    ],
    "English": [
        "1. Breathing: Inhale for 4 seconds, exhale slowly for 4 seconds.",
        "2. Posture: Sit upright and loosen tight clothing.",
        "3. Safety: Do not walk alone; stay near someone who can help.",
        "4. Readiness: Keep your Agreement ID, ID card, and medicines ready.",
    ],
}


def triage_symptoms(symptoms: str) -> str:
    text = (symptoms or "").lower()
    return "CRITICAL" if any(t in text for t in CRITICAL_TERMS) else "MODERATE"


def build_legacy_opening(hospital: str, driver: str, lang: str) -> str:
    if lang == "Tamil":
        return (
            f"பதற்றம் வேண்டாம். {hospital} மருத்துவமனைக்கும் "
            f"ஆம்புலன்ஸ் {driver}-க்கும் தகவல் அனுப்பப்பட்டுவிட்டது. "
            f"நிமிர்ந்து உட்காருங்கள்."
        )
    return (
        f"Stay calm. {hospital} and ambulance {driver} have been alerted. "
        f"Sit upright."
    )


def build_full_patient_script(hospital: str, driver: str, lang: str) -> str:
    opening = build_legacy_opening(hospital, driver, lang)
    cooldown = " ".join(COOLDOWN_STEPS[lang])
    return f"{opening} {cooldown}"


def build_driver_brief(patient_name: str, agreement_id: str, hospital: str, risk: str, lang: str) -> str:
    if lang == "English":
        return f"{risk} alert for {patient_name}. Agreement {agreement_id}. Destination {hospital}."
    return (
        f"{risk} எச்சரிக்கை. நோயாளி {patient_name}, ஒப்பந்தம் {agreement_id}, "
        f"மருத்துவமனை {hospital}."
    )
