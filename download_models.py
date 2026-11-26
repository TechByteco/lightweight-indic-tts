"""Download lightweight open-source Piper ONNX TTS models (and optional KittenTTS Nano)."""

from __future__ import annotations

import argparse
import os
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PIPER_MODELS = {
    "en": (
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/low/en_US-lessac-low.onnx",
        "en_US-lessac-low.onnx",
    ),
    "hi": (
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/rohan/medium/hi_IN-rohan-medium.onnx",
        "hi_IN-rohan-medium.onnx",
    ),
    "ta": (
        "https://huggingface.co/ezhilkumaran/piper-tamil/resolve/main/ta_IN-roja-medium.onnx",
        "ta_IN-roja-medium.onnx",
    ),
    "te": (
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/te/te_IN/maya/medium/te_IN-maya-medium.onnx",
        "te_IN-maya-medium.onnx",
    ),
    "ml": (
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/ml/ml_IN/meera/medium/ml_IN-meera-medium.onnx",
        "ml_IN-meera-medium.onnx",
    ),
    "ar": (
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/kareem/medium/ar_JO-kareem-medium.onnx",
        "ar_JO-kareem-medium.onnx",
    ),
}

KITTEN_FILES = [
    ("https://huggingface.co/KittenML/kitten-tts-nano-0.2/resolve/main/kitten_tts_nano_v0_2.onnx", "kitten_tts_nano_v0_2.onnx"),
    ("https://huggingface.co/KittenML/kitten-tts-nano-0.2/resolve/main/config.json", "config.json"),
    ("https://huggingface.co/KittenML/kitten-tts-nano-0.2/resolve/main/voices.npz", "voices.npz"),
]


def download_file(url: str, dest: str) -> None:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print(f"Already exists: {dest}")
        return
    print(f"Downloading {url} -> {dest}")
    urllib.request.urlretrieve(url, dest)
    print(f"  Saved {os.path.getsize(dest)} bytes")


def main() -> None:
    parser = argparse.ArgumentParser(description="Download lightweight ONNX TTS models")
    parser.add_argument(
        "--langs",
        nargs="+",
        default=list(PIPER_MODELS.keys()),
        choices=list(PIPER_MODELS.keys()),
        help="Languages to download (default: all)",
    )
    parser.add_argument("--kitten", action="store_true", help="Also download KittenTTS Nano v0.2 (23.8 MB)")
    args = parser.parse_args()

    piper_dir = os.path.join(BASE_DIR, "piper")
    for lang in args.langs:
        onnx_url, onnx_name = PIPER_MODELS[lang]
        download_file(onnx_url, os.path.join(piper_dir, onnx_name))
        download_file(onnx_url + ".json", os.path.join(piper_dir, onnx_name + ".json"))

    if args.kitten:
        kitten_dir = os.path.join(BASE_DIR, "kitten-tts-nano-0.2")
        for url, name in KITTEN_FILES:
            download_file(url, os.path.join(kitten_dir, name))


if __name__ == "__main__":
    main()
