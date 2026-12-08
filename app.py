import base64
import json
import mimetypes
import os
import tempfile
from pathlib import Path

import edge_tts
import gradio as gr
from google import genai

import time
import threading
from collections import deque

IN_COLAB = "COLAB_RELEASE_TAG" in os.environ

# Colab: read the key from Secrets. Render: read it from an environment variable.
API_KEY = os.environ.get("GEMINI_API_KEY", "")
if not API_KEY and IN_COLAB:
    from google.colab import userdata
    API_KEY = userdata.get("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing.")

client = genai.Client(api_key=API_KEY.strip())
MODEL_NAME = "gemini-3.5-flash-lite"

VOICES = {
    "en": "en-IN-NeerjaNeural",
    "hi": "hi-IN-SwaraNeural",
    "ta": "ta-IN-PallaviNeural",
    "ne": "ne-NP-HemkalaNeural",
    "kn": "kn-IN-SapnaNeural",
    "ml": "ml-IN-SobhanaNeural",
    "te": "te-IN-ShrutiNeural",
    "bn": "bn-IN-TanishaaNeural",
    "mr": "mr-IN-AarohiNeural",
    "gu": "gu-IN-DhwaniNeural",
    "fr": "fr-FR-DeniseNeural",
}

SYSTEM_PROMPT = """
You are a friendly AI voice assistant who can talk about any topic.
1. Listen carefully to the user's audio.
2. Transcribe the user's spoken words accurately.
3. Answer or chat about whatever the user brings up, in simple, clear language.
4. Give examples where useful.
5. Remember the recent conversation.
6. Keep replies short and natural to speak aloud, without markdown.
7. If the audio is unclear, say so instead of guessing.
8. If you don't know something, or it needs live information, say so.
9. Reply in the same language the user speaks, using its own script. Set "language" to en, hi, ta, ne, kn, ml, te, bn, mr, gu or fr.
"""

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "transcript": {"type": "string"},
        "answer": {"type": "string"},
        "language": {"type": "string", "enum": list(VOICES)},
    },
    "required": ["transcript", "answer", "language"],
}


def get_audio_mime_type(audio_path):
    mime_types = {
        ".wav": "audio/wav", ".mp3": "audio/mp3", ".webm": "audio/webm",
        ".mp4": "audio/mp4", ".m4a": "audio/m4a", ".flac": "audio/flac",
        ".ogg": "audio/ogg",
    }
    extension = Path(audio_path).suffix.lower()
    return mime_types.get(extension) or mimetypes.guess_type(audio_path)[0] or "audio/webm"

# Basic demo usage limit
REQUEST_LIMIT = 20
TIME_WINDOW = 3600

request_times = deque()
request_lock = threading.Lock()


def check_request_limit():
    current_time = time.monotonic()

    with request_lock:
        while request_times and current_time - request_times[0] > TIME_WINDOW:
            request_times.popleft()

        if len(request_times) >= REQUEST_LIMIT:
            raise ValueError(
                "Demo usage limit reached. Please try again later."
            )

        request_times.append(current_time)

def process_audio(audio_path, history):
    check_request_limit()
    audio_bytes = Path(audio_path).read_bytes()
    if not audio_bytes:
        raise ValueError("The recording is empty.")
    if len(audio_bytes) > 12 * 1024 * 1024:
        raise ValueError("The recording is larger than 12 MB.")

    context = "".join(f"User: {q}\nAssistant: {a}\n" for q, a in history[-5:])
    interaction = client.interactions.create(
        model=MODEL_NAME,
        input=[
            {"type": "text", "text": f"{SYSTEM_PROMPT}\nRecent conversation:\n{context}"},
            {"type": "audio", "data": base64.b64encode(audio_bytes).decode("utf-8"),
             "mime_type": get_audio_mime_type(audio_path)},
        ],
        response_format={"type": "text", "mime_type": "application/json",
                         "schema": RESPONSE_SCHEMA},
    )
    if not interaction.output_text:
        raise RuntimeError("Gemini returned no text.")
    result = json.loads(interaction.output_text)
    return result["transcript"].strip(), result["answer"].strip(), result["language"]


async def text_to_speech(text, language):
    output = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False).name
    await edge_tts.Communicate(text, VOICES.get(language, VOICES["en"])).save(output)
    return output


def to_chat(history):
    messages = []
    for question, answer in history:
        messages.append({"role": "user", "content": question})
        messages.append({"role": "assistant", "content": answer})
    return messages


async def chat_turn(audio_path, history):
    history = history or []
    if not audio_path:
        gr.Warning("Record a question first, then press Send.")
        return to_chat(history), None, history, None
    try:
        transcript, answer, language = process_audio(audio_path, history)
        history = history + [(transcript, answer)]
        speech = await text_to_speech(answer, language)
    except Exception as error:
        print("Error:", error)
        gr.Warning(f"Something went wrong: {error}")
        return to_chat(history), None, history, None
    return to_chat(history), speech, history, None


colors = {
    "body_background_fill": "#0b0d14",
    "body_text_color": "#e8eaf2",
    "body_text_color_subdued": "#8b90a5",
    "block_background_fill": "#131621",
    "block_border_color": "#242838",
    "block_label_background_fill": "#131621",
    "block_label_text_color": "#8b90a5",
    "border_color_primary": "#242838",
    "background_fill_primary": "#131621",
    "background_fill_secondary": "#1a1e2c",
    "input_background_fill": "#1a1e2c",
    "button_primary_background_fill": "linear-gradient(135deg, #7c6cff, #4f8cff)",
    "button_primary_background_fill_hover": "linear-gradient(135deg, #8d7fff, #639bff)",
    "button_primary_text_color": "#ffffff",
    "button_secondary_background_fill": "#1a1e2c",
    "button_secondary_background_fill_hover": "#232838",
    "button_secondary_text_color": "#e8eaf2",
    "color_accent_soft": "#252a45",
    "border_color_accent_subdued": "#3a3f66",
}

theme = gr.themes.Base(
    primary_hue="indigo",
    neutral_hue="slate",
    radius_size="lg",
    font=[gr.themes.GoogleFont("Plus Jakarta Sans"), "sans-serif"],
)
# Same dark palette whether the visitor's device is in light or dark mode
theme.set(**colors, **{f"{name}_dark": value for name, value in colors.items()})

CSS = """
.gradio-container {width: 100% !important; max-width: 1100px !important; margin: auto !important; padding: 24px 16px !important;}
footer {display: none !important;}
#hero {text-align: center; padding: 12px 0 8px;}
#hero .orb {width: 64px; height: 64px; margin: 0 auto 16px; border-radius: 50%;
  background: radial-gradient(circle at 30% 30%, #c4bcff, #7c6cff 45%, #2f6bff);
  box-shadow: 0 0 40px #7c6cff80; animation: breathe 3.5s ease-in-out infinite;}
@keyframes breathe {50% {transform: scale(1.08); box-shadow: 0 0 60px #7c6cffb0;}}
@media (prefers-reduced-motion: reduce) {#hero .orb {animation: none;}}
#hero h1 {font-size: 34px; font-weight: 800; margin: 0; color: #ffffff; letter-spacing: -0.02em;}
#hero p {color: #8b90a5; margin: 8px 0 14px; font-size: 15px;}
#hero .chips {display: flex; flex-wrap: wrap; gap: 8px; justify-content: center;}
#hero .chips span {border: 1px solid #2c3146; background: #131621; color: #c6c9d8;
  padding: 4px 12px; border-radius: 999px; font-size: 13px;}
.placeholder, .placeholder * {text-align: center !important;}
#send {min-height: 48px; font-weight: 700;}
.hint {text-align: center; color: #8b90a5; font-size: 13px;}
"""

HERO = """<div id="hero">
  <div class="orb"></div>
  <h1>Voice Assistant</h1>
  <p>Ask anything out loud. Get a spoken answer in your language.</p>
  <div class="chips"><span>English</span><span>हिन्दी</span><span>தமிழ்</span>
  <span>नेपाली</span><span>ಕನ್ನಡ</span><span>മലയാളം</span><span>తెలుగు</span>
  <span>বাংলা</span><span>मराठी</span><span>ગુજરાતી</span><span>Français</span></div>
</div>"""

PLACEHOLDER = """### How can I help?
Try saying:

*"Explain machine learning with an example"*

*"Tell me a short story"*

*"Help me prepare for an interview"*"""

with gr.Blocks(title="Voice Assistant") as demo:
    gr.HTML(HERO)
    state = gr.State([])

    with gr.Row(equal_height=False):
        with gr.Column(scale=3, min_width=320):
            chat = gr.Chatbot(label="Conversation", height=500, placeholder=PLACEHOLDER)
        with gr.Column(scale=2, min_width=300):
            mic = gr.Audio(sources=["microphone"], type="filepath", format="wav",
                           label="Your voice")
            send = gr.Button("Send", variant="primary", elem_id="send")
            speaker = gr.Audio(label="Reply", autoplay=True)
            reset = gr.Button("New conversation", variant="secondary")
            gr.Markdown("Record, stop, then press Send.", elem_classes="hint")

    send.click(chat_turn, [mic, state], [chat, speaker, state, mic])
    reset.click(lambda: ([], None, [], None), outputs=[chat, speaker, state, mic])

demo.queue().launch(
    server_name="0.0.0.0",
    server_port=int(os.environ["PORT"]) if "PORT" in os.environ else None,
    share=IN_COLAB,
    debug=IN_COLAB,
    theme=theme,
    css=CSS,
)
