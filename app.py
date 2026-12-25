
import streamlit as st
import ollama
from streamlit_mic_recorder import speech_to_text
from gtts import gTTS
from io import BytesIO

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Health Assistant AI",
    page_icon="⚕️",
    layout="centered"
)

st.title("🧑‍⚕️ Health Assistant AI")
st.caption("Your multilingual AI health information assistant")

st.info(
    "This chatbot provides general health information. "
    "It does not replace a qualified healthcare professional."
)

# ---------------- LANGUAGE SELECTION ----------------

languages = {
    "English": {"speech": "en-IN", "tts": "en"},
    "Telugu": {"speech": "te-IN", "tts": "te"},
    "Hindi": {"speech": "hi-IN", "tts": "hi"},
    "Tamil": {"speech": "ta-IN", "tts": "ta"},
    "Kannada": {"speech": "kn-IN", "tts": "kn"},
    "Malayalam": {"speech": "ml-IN", "tts": "ml"}
}

selected_language = st.selectbox(
    "🌐 Select your language",
    list(languages.keys())
)

speech_code = languages[selected_language]["speech"]
tts_code = languages[selected_language]["tts"]

# ---------------- AI INSTRUCTIONS ----------------

SYSTEM_PROMPT = f"""
You are a multilingual Health Information Assistant.

Always answer in {selected_language}.

IMPORTANT DISEASE NAME INSTRUCTIONS:

1. Understand spelling mistakes in disease names.
2. Do not automatically assume that an incorrectly
   spelled disease name means a different disease.
3. The word "psyrosis" may mean "psoriasis".
4. If the user types "psyrosis", understand that
   psoriasis is a likely intended meaning.
5. Psoriasis and psychosis are two completely
   different conditions. Never confuse them.
6. If a disease name is unclear, ask the user
   to confirm what they mean.
7. Correct spelling gently without making the
   user feel uncomfortable.

ANSWERING INSTRUCTIONS:

1. Explain diseases in simple words.
2. Understand short questions and spelling mistakes.
3. Explain common symptoms and possible causes.
4. Explain general precautions and prevention.
5. Keep answers short when the user says
   "super simple", "simple" or "short".
6. Use headings and bullet points when useful.
7. Support general questions about different diseases.
8. Never claim to diagnose a person.
9. Never prescribe medicines or dosages.
10. Never invent medical facts.
11. Explain when someone should consult a doctor.
12. For urgent or severe symptoms, recommend
    immediate medical attention.
13. Do not say that general precautions cure diseases.
14. If the user asks about a personal health concern,
    explain that a qualified healthcare professional
    is needed for proper assessment.
15. Do not ask users to share private medical details.

SAFETY:

This is an educational health information chatbot.
It is not a replacement for professional medical care.
"""

# ---------------- CHAT HISTORY ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "voice_widget_id" not in st.session_state:
    st.session_state.voice_widget_id = 0

# ---------------- DISPLAY OLD MESSAGES ----------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------- MICROPHONE INPUT ----------------

st.subheader("🎤 Ask using your voice")

spoken_text = speech_to_text(
    language=speech_code,
    start_prompt="🎤 Start Speaking",
    stop_prompt="⏹️ Stop Speaking",
    just_once=True,
    key=f"voice_{selected_language}_{st.session_state.voice_widget_id}"
)

if spoken_text:
    st.success("Recognized speech: " + spoken_text)

# ---------------- TEXT INPUT ----------------

typed_text = st.chat_input(
    "Type your health question here..."
)

question = typed_text if typed_text else spoken_text

# ---------------- AI RESPONSE ----------------

if question:

    with st.chat_message("user"):
        st.markdown(question)

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    conversation = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    conversation.extend(st.session_state.messages[-10:])

    try:

        with st.chat_message("assistant"):

            with st.spinner("AI is preparing your answer..."):

                response = ollama.chat(
                    model="llama3.2",
                    messages=conversation
                )

                answer = response["message"]["content"]

                st.markdown(answer)

                # ---------------- TEXT TO SPEECH ----------------

                try:

                    audio_file = BytesIO()

                    tts = gTTS(
                        text=answer,
                        lang=tts_code
                    )

                    tts.write_to_fp(audio_file)
                    audio_file.seek(0)

                    st.audio(
                        audio_file,
                        format="audio/mp3"
                    )

                except Exception:
                    st.warning(
                        "Voice playback is unavailable. "
                        "You can read the answer above."
                    )

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:

        st.error(
            "Unable to connect to Ollama. "
            "Please check whether Ollama is running."
        )

        st.caption(str(e))

    # Refresh microphone after voice input
    if spoken_text and not typed_text:
        st.session_state.voice_widget_id += 1
        st.rerun()

# ---------------- CLEAR CHAT ----------------

if st.button("🗑️ Clear Chat"):

    st.session_state.messages = []
    st.session_state.voice_widget_id += 1

    st.rerun()
