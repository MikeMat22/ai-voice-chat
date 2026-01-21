# AI Voice Chat

A local voice assistant built with Streamlit, Ollama, and Whisper. Chat with AI using your voice or text, all running locally on your machine.

## Screenshots

![Settings](docs/screenshot-settings.png)

![Chat](docs/screenshot-chat.png)

## Features

- Voice input with automatic transcription (Whisper)
- Text-to-speech responses (macOS, Linux, Windows)
- Local LLM inference via Ollama (no API keys needed)
- Support for multiple Ollama models
- Adjustable parameters (temperature, max tokens, system prompt)
- Chat export to Markdown
- Typing effect for responses
- Message timestamps

## Requirements

- Python 3.10+
- [Ollama](https://ollama.ai/) installed and running
- At least one Ollama model pulled (e.g., `ollama pull llama3.2`)
- macOS, Linux, or Windows

## Installation

```bash
git clone https://github.com/MikeMat22/ai-voice-chat.git
cd ai-voice-chat

python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or: .venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

Pull an Ollama model if you haven't already:

```bash
ollama pull llama3.2
```

## Usage

Start the app:

```bash
# Using the launch script (macOS/Linux)
./launch.sh

# Or manually
ollama serve  # in one terminal
streamlit run src/app.py  # in another terminal
```

The app runs at `http://localhost:8501`.

### Controls

- Type in the input field to chat via text
- Click the microphone button to record voice input
- Click the stop button to interrupt speech output
- Adjust model, temperature, and other settings in the sidebar

## Architecture

![Architecture](docs/architecture.svg)

## Project Structure

```
├── src/
│   └── app.py              # Main Streamlit application
├── launch.sh               # Quick start script
├── requirements.txt        # Python dependencies
└── docs/
    ├── architecture.svg    # Architecture diagram
    ├── screenshot-settings.png
    └── screenshot-chat.png
```

## Text-to-Speech Support

| Platform | Engine |
|----------|--------|
| macOS    | `say` command (multiple voices available) |
| Linux    | `espeak` (install via `apt install espeak`) |
| Windows  | `pyttsx3` |

## License

MIT