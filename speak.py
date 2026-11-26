"""Lightweight local Piper ONNX TTS CLI & optional HTTP micro-server."""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer

from piper import PiperVoice

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS = {
    "en": os.path.join(BASE_DIR, "piper", "en_US-lessac-low.onnx"),
    "hi": os.path.join(BASE_DIR, "piper", "hi_IN-rohan-medium.onnx"),
    "ta": os.path.join(BASE_DIR, "piper", "ta_IN-roja-medium.onnx"),
    "te": os.path.join(BASE_DIR, "piper", "te_IN-maya-medium.onnx"),
    "ml": os.path.join(BASE_DIR, "piper", "ml_IN-meera-medium.onnx"),
    "ar": os.path.join(BASE_DIR, "piper", "ar_JO-kareem-medium.onnx"),
}
_SCRIPT_RULES = (
    (re.compile(r"[\u0900-\u097F]"), "hi"),
    (re.compile(r"[\u0B80-\u0BFF]"), "ta"),
    (re.compile(r"[\u0C00-\u0C7F]"), "te"),
    (re.compile(r"[\u0D00-\u0D7F]"), "ml"),
    (re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]"), "ar"),
)
_VOICE_CACHE: dict[str, PiperVoice] = {}


def detect_lang(text: str, lang: str = "auto") -> str:
    """Resolve explicit language code or auto-detect by Unicode script."""
    if lang in MODELS:
        return lang
    for pattern, code in _SCRIPT_RULES:
        if pattern.search(text):
            return code
    return "en"


def synthesize_wav_bytes(text: str, lang: str = "auto") -> bytes:
    """Synthesize speech into WAV bytes using a cached PiperVoice."""
    resolved = detect_lang(text, lang)
    voice = _VOICE_CACHE.get(resolved)
    if voice is None:
        voice = PiperVoice.load(MODELS[resolved])
        _VOICE_CACHE[resolved] = voice

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        voice.synthesize_wav(text, wf)
    return buf.getvalue()


class TTSHandler(BaseHTTPRequestHandler):
    """Minimal CORS-enabled HTTP endpoint for local web apps."""

    def _send_cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._send_cors()
        self.end_headers()

    def do_POST(self) -> None:
        if self.path not in ("/tts", "/api/tts"):
            self.send_response(404)
            self._send_cors()
            self.end_headers()
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            text = str(payload.get("text", "")).strip()
            lang = str(payload.get("lang", "auto"))
            if not text:
                self.send_response(400)
                self._send_cors()
                self.end_headers()
                return
            wav_bytes = synthesize_wav_bytes(text[:2000], lang)
            self.send_response(200)
            self._send_cors()
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(wav_bytes)))
            self.end_headers()
            self.wfile.write(wav_bytes)
        except Exception as exc:
            self.send_response(500)
            self._send_cors()
            self.end_headers()
            self.wfile.write(str(exc).encode("utf-8"))

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    parser = argparse.ArgumentParser(description="Piper ONNX TTS helper")
    parser.add_argument("--lang", default="auto", choices=["auto", *MODELS.keys()])
    parser.add_argument("--text", default=None, help="Text to synthesize (or read from stdin)")
    parser.add_argument("--out", default=None, help="Output WAV path (defaults to stdout)")
    parser.add_argument("--serve", action="store_true", help="Run local HTTP server on 127.0.0.1:5055")
    parser.add_argument("--port", type=int, default=5055)
    args = parser.parse_args()

    if args.serve:
        server = HTTPServer(("127.0.0.1", args.port), TTSHandler)
        print(f"Piper TTS server listening on http://127.0.0.1:{args.port}/tts", flush=True)
        server.serve_forever()
        return

    text = args.text if args.text is not None else sys.stdin.read()
    text = text.strip()
    if not text:
        sys.exit(1)

    wav_bytes = synthesize_wav_bytes(text[:2000], args.lang)
    if args.out:
        with open(args.out, "wb") as f:
            f.write(wav_bytes)
    else:
        sys.stdout.buffer.write(wav_bytes)


if __name__ == "__main__":
    main()
