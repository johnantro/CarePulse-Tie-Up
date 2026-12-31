import io
import json
import math
import struct
import wave
import requests
import streamlit as st
import streamlit.components.v1 as components


def make_siren_wav(seconds: float = 32.0, base_freq: float = 920.0) -> bytes:
    rate = 16000
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        total = int(rate * seconds)
        for i in range(total):
            t = i / rate
            freq = base_freq if (int(t * 2) % 2 == 0) else base_freq * 0.67
            amp = 0.55 if (int(t * 4) % 2 == 0) else 0.22
            sample = int(32767 * amp * math.sin(2 * math.pi * freq * t))
            wf.writeframes(struct.pack("<h", sample))
    return buf.getvalue()


def elevenlabs_tts(text: str, api_key: str, voice_id: str) -> bytes | None:
    if not api_key or not voice_id:
        return None
    res = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        json={
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.78, "similarity_boost": 0.8},
        },
        timeout=30,
    )
    res.raise_for_status()
    return res.content


def browser_speak(text: str, lang_code: str = "ta-IN") -> None:
    safe_text = json.dumps(text)
    components.html(
        f"""
        <script>
        if ('speechSynthesis' in window) {{
            window.speechSynthesis.cancel();
            const utter = new SpeechSynthesisUtterance({safe_text});
            utter.lang = '{lang_code}';
            utter.rate = 0.92;
            window.speechSynthesis.speak(utter);
        }}
        </script>
        """,
        height=0,
    )


def play_voice_guide(text: str, lang: str, api_key: str, voice_id: str) -> None:
    played = False
    try:
        audio = elevenlabs_tts(text, api_key.strip(), voice_id.strip())
        if audio:
            st.audio(audio, format="audio/mpeg", autoplay=True)
            st.caption("Engine: ElevenLabs Multilingual TTS")
            played = True
    except Exception as err:
        st.warning(f"ElevenLabs fallback to browser voice: {err}")
    if not played:
        browser_speak(text, "ta-IN" if lang == "Tamil" else "en-IN")
        st.caption("Engine: Browser SpeechSynthesis Fallback")
def stop_browser_speech() -> None:
    components.html(
        """
        <script>
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
        </script>
        """,
        height=0,
    )

