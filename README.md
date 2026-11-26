# Lightweight Multilingual ONNX TTS

CPU-friendly, low-RAM offline Text-to-Speech (TTS) runtime and HTTP micro-server powered by **Piper ONNX** models, supporting **English, Hindi, Tamil, Telugu, Malayalam, and Arabic** with automatic Unicode script detection.

## Supported Languages & Models

| Code | Language | Model | Source |
| :--- | :--- | :--- | :--- |
| `en` | English | `en_US-lessac-low` | `rhasspy/piper-voices` |
| `hi` | Hindi | `hi_IN-rohan-medium` | `rhasspy/piper-voices` |
| `ta` | Tamil | `ta_IN-roja-medium` | `ezhilkumaran/piper-tamil` |
| `te` | Telugu | `te_IN-maya-medium` | `rhasspy/piper-voices` |
| `ml` | Malayalam | `ml_IN-meera-medium` | `rhasspy/piper-voices` |
| `ar` | Arabic | `ar_JO-kareem-medium` | `rhasspy/piper-voices` |

*(Optional: `download_models.py --kitten` also fetches `KittenML/kitten-tts-nano-0.2`, a 23.8 MB English ONNX model.)*

## Setup

```bash
python -m venv .venv
# Windows:
.venv\Scripts\pip install -r requirements.txt
# macOS/Linux:
# .venv/bin/pip install -r requirements.txt

# Download all Piper ONNX models (~63 MB each):
.venv\Scripts\python download_models.py
```

## Usage

### 1. CLI (stdin / `--text` to WAV)
```bash
echo "Hello from local Piper TTS" | .venv\Scripts\python speak.py --lang auto --out hello.wav
.venv\Scripts\python speak.py --lang ta --text "வணக்கம்" --out tamil.wav
```

### 2. Local HTTP Micro-Server (`http://127.0.0.1:5055/tts`)
```bash
.venv\Scripts\python speak.py --serve
```

Send a `POST` request with JSON `{ "text": "...", "lang": "auto" }` to receive `audio/wav`.
