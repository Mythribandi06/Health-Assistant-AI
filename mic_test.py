
import streamlit as st
from streamlit_mic_recorder import speech_to_text

st.title("🎤 Health Assistant - Voice Test")

language = st.selectbox(
    "Choose your language",
    ["English", "Telugu", "Hindi", "Tamil", "Kannada", "Malayalam"]
)

language_codes = {
    "English": "en-IN",
    "Telugu": "te-IN",
    "Hindi": "hi-IN",
    "Tamil": "ta-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN"
}

st.write("Press the microphone button and speak.")

text = speech_to_text(
    language=language_codes[language],
    start_prompt="🎤 Start Speaking",
    stop_prompt="⏹️ Stop Speaking",
    just_once=True,
    key="voice_input"
)

if text:
    st.success("Your speech was converted into text!")
    st.write(text)
