#!/usr/bin/env python3
"""
Basic usage example: Generate speech and save to a file.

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


def main() -> None:
    # Step 1: Initialize client (uses ELEVENLABS_API_KEY env var)
    client = create_client()

    # Step 2: Resolve a voice
    voice_id = resolve_voice_id(client, voice_name="Sarah")

    # Step 3: Generate speech
    text = "Hello! This is a demonstration of the ElevenLabs text to speech API."
    audio = generate_batch(
        client=client,
        text=text,
        voice_id=voice_id,
        model_id="eleven_multilingual_v2",
        output_format="mp3_44100_128",
    )

    # Step 4: Save the audio
    save_audio(audio, "output/hello.mp3")
    print("Audio saved to output/hello.mp3")


if __name__ == "__main__":
    main()
