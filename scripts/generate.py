#!/usr/bin/env python3
"""
Generate speech audio from text using the ElevenLabs API.

This is the main entry point for the Text-to-Speech Generation workflow.
It supports both batch and streaming generation modes, configurable via
a YAML config file or CLI flags.

Usage:
    # Generate with defaults (reads config/default.yaml)
    python scripts/generate.py --text "Hello, welcome to ElevenLabs."

    # Use a specific voice and model
    python scripts/generate.py \\
        --text "Bonjour le monde!" \\
        --voice-name "Sarah" \\
        --model-id eleven_multilingual_v2 \\
        --output output/bonjour.mp3

    # Stream audio for low-latency playback
    python scripts/generate.py \\
        --text "Streaming makes everything faster." \\
        --mode stream

    # Read text from a file
    python scripts/generate.py --text-file input.txt --output output/narration.mp3

    # Use a custom config
    python scripts/generate.py --config config/custom.yaml --text "Custom config."
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path so src/ is importable
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.audio import play_audio, save_audio, stream_audio
from src.config import load_config, merge_cli_overrides
from src.tts import create_client, generate_batch, generate_stream
from src.voices import resolve_voice_id

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate speech from text using ElevenLabs TTS.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Input
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--text", type=str, help="Text to convert to speech."
    )
    input_group.add_argument(
        "--text-file", type=str, help="Path to a text file to read input from."
    )

    # Config
    parser.add_argument(
        "--config", type=str, default=None,
        help="Path to YAML config file (default: config/default.yaml).",
    )

    # Client
    parser.add_argument("--api-key", dest="api_key", type=str, help="ElevenLabs API key.")

    # Voice
    parser.add_argument("--voice-id", dest="voice_id", type=str, help="Voice ID to use.")
    parser.add_argument("--voice-name", dest="voice_name", type=str, help="Search for a voice by name.")

    # Model
    parser.add_argument(
        "--model-id", dest="model_id", type=str,
        help="TTS model ID (e.g. eleven_multilingual_v2, eleven_flash_v2_5).",
    )

    # Output
    parser.add_argument(
        "--format", type=str,
        help="Audio output format (e.g. mp3_44100_128, pcm_16000).",
    )
    parser.add_argument("--output", type=str, help="File path to save the generated audio.")
    parser.add_argument(
        "--play", action="store_true", default=False,
        help="Play the audio after generation.",
    )

    # Generation
    parser.add_argument(
        "--mode", type=str, choices=["batch", "stream"],
        help="Generation mode: batch (default) or stream.",
    )
    parser.add_argument("--language", type=str, help="ISO language code (e.g. en, fr, es).")
    parser.add_argument("--seed", type=int, help="Random seed for reproducibility.")

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Load and merge configuration
    config = load_config(args.config)
    config = merge_cli_overrides(config, args)

    # Resolve input text
    if args.text:
        text = args.text
    else:
        text_path = Path(args.text_file)
        if not text_path.exists():
            logger.error("Text file not found: %s", text_path)
            sys.exit(1)
        text = text_path.read_text(encoding="utf-8").strip()

    if not text:
        logger.error("Input text is empty.")
        sys.exit(1)

    logger.info("Input text (%d chars): %s", len(text), text[:80] + ("..." if len(text) > 80 else ""))

    # Step 1: Client initialization
    client_cfg = config.get("client", {})
    client = create_client(
        api_key=client_cfg.get("api_key"),
        timeout=client_cfg.get("timeout"),
    )

    # Step 2: Voice selection
    voice_cfg = config.get("voice", {})
    voice_id = resolve_voice_id(
        client,
        voice_id=voice_cfg.get("voice_id"),
        voice_name=voice_cfg.get("search_name"),
    )

    # Step 3: Model and format selection
    model_cfg = config.get("model", {})
    model_id = model_cfg.get("model_id", "eleven_multilingual_v2")

    output_cfg = config.get("output", {})
    output_format = output_cfg.get("format", "mp3_44100_128")
    output_file = output_cfg.get("file")

    # Step 4: Audio generation
    gen_cfg = config.get("generation", {})
    mode = gen_cfg.get("mode", "batch")
    generation_kwargs = {
        "client": client,
        "text": text,
        "voice_id": voice_id,
        "model_id": model_id,
        "output_format": output_format,
        "voice_settings": voice_cfg.get("settings"),
        "language_code": gen_cfg.get("language_code"),
        "seed": gen_cfg.get("seed"),
    }

    if mode == "stream":
        logger.info("Using streaming generation mode")
        audio_iter = generate_stream(**generation_kwargs)

        # Step 5: Audio output (streaming)
        if args.play or not output_file:
            audio_bytes = stream_audio(audio_iter)
            if output_file:
                save_audio(audio_bytes, output_file)
        else:
            # Collect stream and save
            audio_bytes = b"".join(audio_iter)
            save_audio(audio_bytes, output_file)
    else:
        logger.info("Using batch generation mode")
        audio_iter = generate_batch(**generation_kwargs)

        # Collect full audio
        audio_bytes = b"".join(audio_iter)
        logger.info("Generated %d bytes of audio", len(audio_bytes))

        # Step 5: Audio output (batch)
        if output_file:
            save_audio(audio_bytes, output_file)

        if args.play:
            play_audio(audio_bytes)

    logger.info("Text-to-speech generation completed successfully!")


if __name__ == "__main__":
    main()
