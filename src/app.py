import streamlit as st
import ollama
import subprocess
import threading
import platform
import time
import sounddevice as sd
import numpy as np
from scipy.io import wavfile
import tempfile
import os
from faster_whisper import WhisperModel
from datetime import datetime
import json

# ==============================================================================
# STREAMLIT PAGE CONFIGURATION
# ==============================================================================
st.set_page_config(
    page_title="AI Voice Chat Pro",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# CUSTOM CSS - ENHANCED WITH INPUT BAR BUTTONS
# ==============================================================================
def load_custom_css():
    """
    Apply custom CSS styling with input bar integrated buttons
    """
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&display=swap');
    
    .main {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #0a0a0a 100%);
        font-family: 'Orbitron', sans-serif;
    }
    
    .stChatMessage {
        background: rgba(15, 15, 35, 0.9) !important;
        border: 2px solid transparent !important;
        border-radius: 15px !important;
        padding: 1.5rem !important;
        margin: 1rem 0 !important;
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.2), 0 0 40px rgba(255, 0, 255, 0.1) !important;
        background-clip: padding-box !important;
        position: relative !important;
    }
    
    .stChatMessage::before {
        content: '';
        position: absolute;
        top: -2px; left: -2px; right: -2px; bottom: -2px;
        background: linear-gradient(45deg, #00ffff, #ff00ff, #00ff00, #ff00ff, #00ffff);
        background-size: 400% 400%;
        border-radius: 15px;
        z-index: -1;
        animation: neonBorder 3s ease infinite;
    }
    
    @keyframes neonBorder {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    .stChatMessage p {
        color: #00ffff !important;
        text-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
        font-size: 1.05rem !important;
        line-height: 1.6 !important;
    }
    
    .stChatMessage[data-testid*="user"] p {
        color: #00ff88 !important;
        text-shadow: 0 0 10px rgba(0, 255, 136, 0.5);
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1e 0%, #1a1a2e 100%) !important;
        border-right: 2px solid #00ffff !important;
        box-shadow: 0 0 30px rgba(0, 255, 255, 0.3);
    }
    
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    
    [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #00ffff !important;
        text-shadow: 0 0 15px rgba(0, 255, 255, 0.7);
    }
    
    /* Enhanced input container - FIXED TO BOTTOM */
    .stChatInputContainer {
    position: fixed !important;
    bottom: 0 !important;
    left: 0 !important;
    right: 0 !important;
    z-index: 1000 !important;
    border-top: 2px solid rgba(0, 255, 255, 0.3);
    padding: 1rem !important;
    background: rgba(15, 15, 35, 0.98) !important;
    backdrop-filter: blur(10px) !important;
    box-shadow: 0 -5px 20px rgba(0, 255, 255, 0.2) !important;
    }
    
    .stChatInput {
        position: relative;
    }
    
    .stChatInput input {
        background: rgba(10, 10, 25, 0.9) !important;
        color: #00ffff !important;
        border: 2px solid #00ffff !important;
        border-radius: 25px !important;
        padding: 1rem 8rem 1rem 1.5rem !important;
        font-size: 1rem !important;
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.3);
    }
    
    .stChatInput input:focus {
        box-shadow: 0 0 30px rgba(0, 255, 255, 0.6) !important;
        border-color: #ff00ff !important;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #00ffff 0%, #ff00ff 100%) !important;
        color: #000000 !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 0.7rem 2rem !important;
        font-weight: 700 !important;
        font-family: 'Orbitron', sans-serif !important;
        text-transform: uppercase !important;
        letter-spacing: 2px !important;
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.5), 0 0 40px rgba(255, 0, 255, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.05) !important;
        box-shadow: 0 0 30px rgba(0, 255, 255, 0.8), 0 0 60px rgba(255, 0, 255, 0.5) !important;
    }
    
    /* Small icon buttons */
    .small-button > button {
        padding: 0.4rem 0.8rem !important;
        font-size: 0.85rem !important;
        min-height: 2rem !important;
    }
    
    .stSelectbox, .stTextArea, .stSlider {
        color: #00ffff !important;
    }
    
    .stSelectbox > div > div, .stTextArea > div > div > textarea {
        background: rgba(10, 10, 25, 0.9) !important;
        color: #00ffff !important;
        border: 2px solid #00ffff !important;
        border-radius: 10px !important;
    }
    
    h1 {
        color: #00ffff !important;
        text-shadow: 0 0 20px rgba(0, 255, 255, 0.8), 0 0 40px rgba(255, 0, 255, 0.5), 0 0 60px rgba(0, 255, 255, 0.3) !important;
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 900 !important;
        letter-spacing: 3px !important;
        animation: glow 2s ease-in-out infinite alternate;
    }
    
    @keyframes glow {
        from { text-shadow: 0 0 20px rgba(0, 255, 255, 0.8), 0 0 40px rgba(255, 0, 255, 0.5); }
        to { text-shadow: 0 0 30px rgba(0, 255, 255, 1), 0 0 60px rgba(255, 0, 255, 0.8), 0 0 80px rgba(0, 255, 255, 0.6); }
    }
    
    .stSuccess, .stInfo {
        background: rgba(0, 255, 136, 0.1) !important;
        color: #00ff88 !important;
        border: 2px solid #00ff88 !important;
        border-radius: 10px !important;
        box-shadow: 0 0 15px rgba(0, 255, 136, 0.3);
    }
    
    .stWarning {
        background: rgba(255, 255, 0, 0.1) !important;
        color: #ffff00 !important;
        border: 2px solid #ffff00 !important;
        border-radius: 10px !important;
        box-shadow: 0 0 15px rgba(255, 255, 0, 0.3);
    }
    
    .stError {
        background: rgba(255, 0, 0, 0.1) !important;
        color: #ff6b6b !important;
        border: 2px solid #ff6b6b !important;
        border-radius: 10px !important;
        box-shadow: 0 0 15px rgba(255, 0, 0, 0.3);
    }
    
    .stSpinner > div {
        border-top-color: #00ffff !important;
        border-right-color: #ff00ff !important;
        border-bottom-color: #00ff00 !important;
        border-left-color: #ffff00 !important;
    }
    
    .main p, .main li, .main span {
        color: #e0e0e0 !important;
    }
    
    .stCaption {
        color: #888888 !important;
        text-align: center;
    }
    
    hr {
        border: none !important;
        height: 2px !important;
        background: linear-gradient(90deg, transparent, #00ffff, transparent) !important;
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
    }
    
    /* Timestamp styling */
    .timestamp {
        color: #666 !important;
        font-size: 0.75rem !important;
        opacity: 0.6;
    }
    
    /* Loading skeleton */
    .skeleton {
        animation: skeleton-loading 1s linear infinite alternate;
    }
    
    @keyframes skeleton-loading {
        0% { background-color: rgba(0, 255, 255, 0.1); }
        100% { background-color: rgba(0, 255, 255, 0.3); }
    }
    </style>
    """, unsafe_allow_html=True)

load_custom_css()

# ==============================================================================
# WHISPER MODEL INITIALIZATION
# ==============================================================================
@st.cache_resource
def load_whisper_model():
    """Load Whisper model for speech-to-text"""
    try:
        model = WhisperModel("base", device="cpu", compute_type="int8")
        return model
    except Exception as e:
        st.error(f"Error loading Whisper model: {e}")
        return None

whisper_model = load_whisper_model()

# ==============================================================================
# OLLAMA MODEL DETECTION
# ==============================================================================
@st.cache_data(ttl=60)
def get_available_ollama_models():
    """
    Get list of installed Ollama models with full names.
    Returns full model names including tags (e.g., 'llama3.2:latest')
    """
    try:
        result = ollama.list()
        # Keep full model names (including tag like :latest)
        models = [model['name'] for model in result['models']]
        
        if not models:
            return ["llama2"]
        
        # Sort and return unique models
        return sorted(list(set(models)))
    except Exception as e:
        st.warning(f"Could not fetch Ollama models: {e}")
        return ["llama2", "mistral"]

# ==============================================================================
# VOICE CONFIGURATION
# ==============================================================================
def get_available_voices():
    """Get list of available macOS voices"""
    if platform.system() != "Darwin":
        return [("System Default", "default")]
    
    voices = [
        ("System Default (Best Quality)", "default"),
        ("Alex (US Male)", "Alex"),
        ("Samantha (US Female)", "Samantha"),
        ("Daniel (UK Male)", "Daniel"),
        ("Karen (Australian Female)", "Karen"),
        ("Moira (Irish Female)", "Moira"),
        ("Rishi (Indian Male)", "Rishi"),
        ("Tessa (South African Female)", "Tessa"),
        ("Fiona (Scottish Female)", "Fiona"),
    ]
    return voices

# ==============================================================================
# AUDIO RECORDING
# ==============================================================================
def record_audio(duration=5, sample_rate=16000):
    """Record audio from microphone"""
    try:
        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype=np.int16
        )
        sd.wait()
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        wavfile.write(temp_file.name, sample_rate, recording)
        return temp_file.name
    except Exception as e:
        st.error(f"Error recording audio: {e}")
        return None

# ==============================================================================
# SPEECH-TO-TEXT
# ==============================================================================
def transcribe_audio(audio_file_path):
    """Transcribe audio file to text using Whisper"""
    if not whisper_model:
        st.error("Whisper model not loaded!")
        return None
    
    try:
        segments, info = whisper_model.transcribe(audio_file_path, beam_size=5)
        transcription = " ".join([segment.text for segment in segments])
        os.remove(audio_file_path)
        return transcription.strip()
    except Exception as e:
        st.error(f"Error transcribing audio: {e}")
        return None

# ==============================================================================
# TTS CONTROLLER WITH STOP FUNCTIONALITY
# ==============================================================================
class TTSController:
    """Controller for Text-to-Speech with ability to stop playback"""
    def __init__(self):
        self.current_process = None
        self.is_speaking = False
    
    def speak(self, text, voice="default", rate=175):
        """Start speaking text"""
        self.stop()
        
        def _speak():
            try:
                self.is_speaking = True
                system = platform.system()
                
                if system == "Darwin":
                    if voice == "default":
                        self.current_process = subprocess.Popen(['say', '-r', str(rate), text])
                    else:
                        self.current_process = subprocess.Popen(['say', '-v', voice, '-r', str(rate), text])
                    self.current_process.wait()
                elif system == "Linux":
                    try:
                        self.current_process = subprocess.Popen(['espeak', text])
                        self.current_process.wait()
                    except FileNotFoundError:
                        print("Error: espeak not installed")
                elif system == "Windows":
                    try:
                        import pyttsx3
                        engine = pyttsx3.init()
                        engine.say(text)
                        engine.runAndWait()
                    except Exception as e:
                        print(f"Error with pyttsx3: {e}")
            except Exception as e:
                print(f"Error during speech playback: {e}")
            finally:
                self.is_speaking = False
                self.current_process = None
        
        speech_thread = threading.Thread(target=_speak)
        speech_thread.daemon = True
        speech_thread.start()
    
    def stop(self):
        """Stop current speech"""
        if self.current_process and self.is_speaking:
            try:
                self.current_process.terminate()
                self.current_process.wait(timeout=1)
            except:
                try:
                    self.current_process.kill()
                except:
                    pass
            finally:
                self.is_speaking = False
                self.current_process = None

# ==============================================================================
# OLLAMA AI COMMUNICATION
# ==============================================================================
def get_ai_response(user_message, model_name="llama2", system_prompt=None, temperature=0.7, max_tokens=2048):
    """Send message to Ollama AI and return response"""
    try:
        messages = []
        
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        
        messages.append({'role': 'user', 'content': user_message})
        
        response = ollama.chat(
            model=model_name,
            messages=messages,
            options={
                'temperature': temperature,
                'num_predict': max_tokens
            }
        )
        
        return response['message']['content']
    except Exception as e:
        st.error(f"Error communicating with Ollama: {e}")
        return None

# ==============================================================================
# TYPING EFFECT
# ==============================================================================
def display_with_typing_effect(text, placeholder, delay=0.01):
    """Display text with typing effect"""
    displayed_text = ""
    for char in text:
        displayed_text += char
        placeholder.markdown(displayed_text)
        time.sleep(delay)

# ==============================================================================
# CHAT EXPORT
# ==============================================================================
def export_chat(messages, format="txt"):
    """Export chat history to text or markdown"""
    if format == "txt":
        content = "AI VOICE CHAT PRO - CONVERSATION EXPORT\n"
        content += f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        content += "=" * 60 + "\n\n"
        
        for msg in messages:
            role = "USER" if msg["role"] == "user" else "AI"
            timestamp = msg.get("timestamp", "")
            content += f"[{timestamp}] {role}:\n{msg['content']}\n\n"
        
        return content
    
    elif format == "md":
        content = "# AI Voice Chat Pro - Conversation Export\n\n"
        content += f"**Exported:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        content += "---\n\n"
        
        for msg in messages:
            role = "**User**" if msg["role"] == "user" else "**AI**"
            timestamp = msg.get("timestamp", "")
            content += f"### {role} ({timestamp})\n\n{msg['content']}\n\n"
        
        return content

# ==============================================================================
# TOKEN COUNTER (APPROXIMATE)
# ==============================================================================
def estimate_tokens(messages):
    """Rough estimate of tokens in conversation"""
    total_chars = sum(len(msg['content']) for msg in messages)
    return total_chars // 4  # Rough approximation: 1 token ~ 4 chars

# ==============================================================================
# SESSION STATE INITIALIZATION
# ==============================================================================
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'voice_enabled' not in st.session_state:
    st.session_state.voice_enabled = True

if 'typing_effect' not in st.session_state:
    st.session_state.typing_effect = True

if 'selected_voice' not in st.session_state:
    st.session_state.selected_voice = "default"

if 'speech_rate' not in st.session_state:
    st.session_state.speech_rate = 175

if 'system_prompt' not in st.session_state:
    st.session_state.system_prompt = ""

if 'recording_duration' not in st.session_state:
    st.session_state.recording_duration = 5

if 'auto_speak' not in st.session_state:
    st.session_state.auto_speak = True

if 'tts_controller' not in st.session_state:
    st.session_state.tts_controller = TTSController()

if 'temperature' not in st.session_state:
    st.session_state.temperature = 0.7

if 'max_tokens' not in st.session_state:
    st.session_state.max_tokens = 2048

if 'show_timestamps' not in st.session_state:
    st.session_state.show_timestamps = True

# ==============================================================================
# MAIN UI
# ==============================================================================

st.title("AI VOICE CHAT PRO")
st.markdown("Made in Czech Republic")
st.markdown("---")

# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    st.header("SETTINGS")
    
    # Model selection
    available_models = get_available_ollama_models()
    
    if len(available_models) > 0:
        model_choice = st.selectbox(
            "AI Model:",
            available_models,
            help="Models installed on your Ollama instance"
        )
        st.success(f"{len(available_models)} model(s) available")
    else:
        st.error("No Ollama models found")
        model_choice = "llama2"
    
    st.markdown("---")
    
    # AI Personality
    st.subheader("AI PERSONALITY")
    
    personality_presets = {
        "Default": "",
        "Professional Assistant": "You are a professional and helpful assistant. Be concise and formal.",
        "Friendly Tutor": "You are a friendly and patient tutor. Explain things clearly with examples.",
        "Creative Writer": "You are a creative and imaginative writer. Use vivid descriptions and metaphors.",
        "Code Expert": "You are an expert programmer. Provide clean, efficient code with explanations.",
        "Pirate": "You are a friendly pirate. Speak like a pirate with 'arrr' and sea references!",
        "Shakespeare": "You speak in the style of William Shakespeare with poetic, dramatic language.",
        "Custom": "custom"
    }
    
    selected_personality = st.selectbox("Personality preset:", list(personality_presets.keys()))
    
    if selected_personality == "Custom":
        st.session_state.system_prompt = st.text_area(
            "Custom system prompt:",
            value=st.session_state.system_prompt,
            height=100
        )
    else:
        st.session_state.system_prompt = personality_presets[selected_personality]
    
    if st.session_state.system_prompt:
        st.info(f"Active: {selected_personality}")
    
    st.markdown("---")
    
    # Advanced AI Settings
    st.subheader("AI PARAMETERS")
    
    st.session_state.temperature = st.slider(
        "Temperature (creativity):",
        min_value=0.0,
        max_value=1.0,
        value=st.session_state.temperature,
        step=0.1,
        help="Higher = more creative, Lower = more focused"
    )
    
    st.session_state.max_tokens = st.slider(
        "Max tokens (response length):",
        min_value=256,
        max_value=4096,
        value=st.session_state.max_tokens,
        step=256,
        help="Maximum length of AI response"
    )
    
    st.markdown("---")
    
    # Voice Settings
    st.subheader("VOICE SETTINGS")
    
    st.session_state.voice_enabled = st.checkbox(
        "Enable voice responses",
        value=st.session_state.voice_enabled
    )
    
    if st.session_state.voice_enabled:
        if platform.system() == "Darwin":
            available_voices = get_available_voices()
            voice_options = [name for name, _ in available_voices]
            voice_ids = [vid for _, vid in available_voices]
            
            selected_index = st.selectbox(
                "Select voice:",
                range(len(voice_options)),
                format_func=lambda x: voice_options[x],
                index=voice_ids.index(st.session_state.selected_voice) if st.session_state.selected_voice in voice_ids else 0
            )
            
            st.session_state.selected_voice = voice_ids[selected_index]
            
            st.session_state.speech_rate = st.slider(
                "Speech rate (words/min):",
                min_value=100,
                max_value=300,
                value=st.session_state.speech_rate,
                step=25
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("TEST", use_container_width=True, key="test_voice_sidebar"):
                    st.session_state.tts_controller.speak(
                        "Hello! This is a test.",
                        voice=st.session_state.selected_voice,
                        rate=st.session_state.speech_rate
                    )
            
            with col2:
                if st.button("STOP", use_container_width=True, key="stop_voice_sidebar"):
                    st.session_state.tts_controller.stop()
                    st.success("Stopped!")
        else:
            st.info("Voice customization available on macOS")
    
    st.markdown("---")
    
    # Microphone Settings
    st.subheader("MICROPHONE")
    
    st.session_state.recording_duration = st.slider(
        "Recording duration (seconds):",
        min_value=2,
        max_value=30,
        value=st.session_state.recording_duration,
        step=1
    )
    
    st.session_state.auto_speak = st.checkbox(
        "Auto-speak AI responses",
        value=st.session_state.auto_speak
    )
    
    st.markdown("---")
    
    # UI Settings
    st.subheader("INTERFACE")
    
    st.session_state.typing_effect = st.checkbox(
        "Enable typing effect",
        value=st.session_state.typing_effect
    )
    
    st.session_state.show_timestamps = st.checkbox(
        "Show message timestamps",
        value=st.session_state.show_timestamps
    )
    
    st.markdown("---")
    
    # Export & Clear
    st.subheader("DATA")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("EXPORT", use_container_width=True):
            if st.session_state.messages:
                chat_export = export_chat(st.session_state.messages, format="md")
                st.download_button(
                    label="Download .md",
                    data=chat_export,
                    file_name=f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown"
                )
            else:
                st.warning("No messages to export!")
    
    with col2:
        if st.button("CLEAR", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    
    st.markdown("---")
    
    # System Info
    st.subheader("SYSTEM INFO")
    
    token_count = estimate_tokens(st.session_state.messages)
    
    st.markdown(f"**OS:** {platform.system()}")
    if platform.system() == "Darwin":
        voice_display = "System Default" if st.session_state.selected_voice == "default" else st.session_state.selected_voice
        st.markdown(f"**Voice:** {voice_display}")
        st.markdown(f"**Rate:** {st.session_state.speech_rate} wpm")
    st.markdown(f"**Whisper:** {'Loaded' if whisper_model else 'Not loaded'}")
    st.markdown(f"**Models:** {len(available_models)} installed")
    st.markdown(f"**Tokens:** ~{token_count}")
    st.success("All systems ready!")
    
    st.markdown("---")
    st.caption("Shortcuts: Cmd+Enter (Record) | Esc (Stop)")

# ==============================================================================
# CHAT HISTORY DISPLAY WITH ACTION BUTTONS
# ==============================================================================
for idx, message in enumerate(st.session_state.messages):
    if message["role"] == "user":
        with st.chat_message("user"):
            st.markdown(message["content"])
            if st.session_state.show_timestamps:
                st.caption(message.get('timestamp', ''))
    else:
        with st.chat_message("assistant"):
            st.markdown(message["content"])
            if st.session_state.show_timestamps:
                st.caption(message.get('timestamp', ''))
            
            # Action buttons for AI responses
            col1, col2, col3 = st.columns([1, 1, 4])
            with col1:
                if st.button("COPY", key=f"copy_{idx}", help="Copy to clipboard"):
                    st.code(message["content"], language=None)
                    st.success("Copied!")
            
            with col2:
                # Regenerate button only for last message
                if idx == len(st.session_state.messages) - 1:
                    if st.button("RETRY", key=f"regen_{idx}", help="Regenerate response"):
                        # Remove last AI response
                        st.session_state.messages.pop()
                        # Get previous user message
                        if st.session_state.messages:
                            last_user_msg = st.session_state.messages[-1]["content"]
                            st.rerun()

# ==============================================================================
# CUSTOM INPUT BAR WITH INTEGRATED BUTTONS
# ==============================================================================

# Create columns for input bar layout
input_col1, input_col2, input_col3 = st.columns([6, 1, 1])

with input_col1:
    user_input = st.chat_input("Type your message... ", key="main_input")

with input_col2:
    if st.button("MIC", key="record_btn", help="Record voice message", use_container_width=True):
        st.session_state.tts_controller.stop()
        
        with st.spinner(f"Recording for {st.session_state.recording_duration} seconds..."):
            audio_file = record_audio(duration=st.session_state.recording_duration)
        
        if audio_file:
            with st.spinner("Transcribing..."):
                transcription = transcribe_audio(audio_file)
            
            if transcription:
                timestamp = datetime.now().strftime("%H:%M:%S")
                
                st.session_state.messages.append({
                    "role": "user",
                    "content": transcription,
                    "timestamp": timestamp
                })
                
                with st.spinner("Processing..."):
                    ai_response = get_ai_response(
                        transcription,
                        model_name=model_choice,
                        system_prompt=st.session_state.system_prompt,
                        temperature=st.session_state.temperature,
                        max_tokens=st.session_state.max_tokens
                    )
                
                if ai_response:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": ai_response,
                        "timestamp": datetime.now().strftime("%H:%M:%S")
                    })
                    
                    if st.session_state.auto_speak and st.session_state.voice_enabled:
                        st.session_state.tts_controller.speak(
                            ai_response,
                            voice=st.session_state.selected_voice,
                            rate=st.session_state.speech_rate
                        )
                    
                    st.rerun()

with input_col3:
    if st.button("STOP", key="stop_btn", help="Stop speaking", use_container_width=True):
        st.session_state.tts_controller.stop()
        st.toast("Stopped!")

# ==============================================================================
# HANDLE TEXT INPUT
# ==============================================================================
if user_input:
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    with st.chat_message("user"):
        st.markdown(user_input)
        if st.session_state.show_timestamps:
            st.caption(timestamp)
    
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "timestamp": timestamp
    })
    
    with st.chat_message("assistant"):
        with st.spinner("Processing..."):
            ai_response = get_ai_response(
                user_input,
                model_name=model_choice,
                system_prompt=st.session_state.system_prompt,
                temperature=st.session_state.temperature,
                max_tokens=st.session_state.max_tokens
            )
        
        if ai_response:
            if st.session_state.typing_effect:
                response_placeholder = st.empty()
                display_with_typing_effect(ai_response, response_placeholder, delay=0.01)
            else:
                st.markdown(ai_response)
            
            if st.session_state.show_timestamps:
                st.caption(datetime.now().strftime('%H:%M:%S'))
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": ai_response,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })
            
            if st.session_state.voice_enabled:
                st.session_state.tts_controller.speak(
                    ai_response,
                    voice=st.session_state.selected_voice,
                    rate=st.session_state.speech_rate
                )
                st.toast("Playing response...")

# ==============================================================================
# KEYBOARD SHORTCUTS INFO
# ==============================================================================
st.markdown("---")
st.caption("AI Voice Chat Pro | Built by Michal Matejcek using Streamlit + Ollama + Whisper")