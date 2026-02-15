#!/usr/bin/env python3
"""
Multilingual example: Generate speech in different languages.

The Multilingual v2 and v3 models support 29+ languages. Pass a
language_code hint to improve pronunciation for non-English text.

Prerequisites:
    export ELEVENLABS_API_KEY="your-api-key"
    pip install -r requirements.txt
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.audio import save_audio
from src.tts import create_client, generate_batch
from src.voices import resolve_voice_id

SAMPLES = [
    ("en", "Good morning! How are you doing today?"),
    ("es", "Buenos dias! Como estas hoy?"),
    ("fr", "Bonjour! Comment allez-vous aujourd'hui?"),
    ("de", "Guten Morgen! Wie geht es Ihnen heute?"),
    ("ja", "おはようございます！今日はお元気ですか？"),
]


def main() -> None:
    client = create_client()
    voice_id = resolve_voice_id(client, voice_name="Sarah")

    for lang_code, text in SAMPLES:
        print(f"Generating [{lang_code}]: {text}")
        audio = generate_batch(
            client=client,
            text=text,
            voice_id=voice_id,
            model_id="eleven_multilingual_v2",
            language_code=lang_code,
        )
        output_path = f"output/multilingual_{lang_code}.mp3"
        save_audio(audio, output_path)
        print(f"  -> Saved to {output_path}")

    print("\nAll languages generated successfully!")


if __name__ == "__main__":
    main()
