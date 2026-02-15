#!/usr/bin/env python3
"""
Streaming example: Generate and play audio with low-latency streaming.

This example uses streaming mode to begin playback before the full
audio is generated, reducing perceived latency.

Prerequisites:
    export ELEVENLABS_API_KEY="your-api-key"
    pip install -r requirements.txt
    # mpv must be installed for streaming playback
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.audio import save_audio, stream_audio
from src.tts import create_client, generate_stream
from src.voices import resolve_voice_id


def main() -> None:
    client = create_client()
    voice_id = resolve_voice_id(client, voice_name="Sarah")

    text = (
        "Streaming mode is great for interactive applications. "
        "Audio starts playing before the full generation completes, "
        "so the user hears the first words almost immediately."
    )

    # Generate with streaming
    audio_stream = generate_stream(
        client=client,
        text=text,
        voice_id=voice_id,
        model_id="eleven_flash_v2_5",  # Low-latency model pairs well with streaming
        output_format="mp3_44100_128",
    )

    # Stream plays via mpv and returns the full audio bytes
    audio_bytes = stream_audio(audio_stream)

    # Optionally save the result
    save_audio(audio_bytes, "output/streamed.mp3")
    print("Streaming complete. Audio saved to output/streamed.mp3")


if __name__ == "__main__":
    main()
