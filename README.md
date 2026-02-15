# ElevenLabs Text-to-Speech Generation

> Convert text into high-quality speech audio using the ElevenLabs TTS API with multiple models, voices, and output formats.

## Overview

### What is this?

This workflow automates speech audio generation from text input using the [ElevenLabs](https://elevenlabs.io/) Python SDK. It handles client setup, voice selection, model configuration, audio generation (batch or streaming), and output (save to file or playback) in a single, configurable pipeline.

### Why use this?

Building text-to-speech into an application involves juggling API authentication, voice discovery, model tradeoffs, output format selection, and audio handling. This workflow packages all of those steps into a clean CLI tool and reusable Python modules so you can focus on your content instead of API plumbing.

### When to use this?

Use this workflow when you need to programmatically convert text to spoken audio — for example:

- **Voiceover generation** — produce narration for videos, presentations, or e-learning content
- **Audiobook / podcast creation** — turn long-form text into spoken audio files
- **Application integration** — embed TTS in a chatbot, IVR, or accessibility feature
- **Multilingual content** — generate speech in 70+ languages with native-sounding pronunciation
- **Rapid prototyping** — quickly iterate on voice, model, and settings to find the right sound

---

## Quick Start

### Prerequisites

- Python 3.10+
- An [ElevenLabs API key](https://elevenlabs.io/app/settings/api-keys)
- (Optional) `ffplay` from [ffmpeg](https://ffmpeg.org/) for local audio playback
- (Optional) [mpv](https://mpv.io/) for streaming playback

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-elevenlabs-elevenlabs-python-text-to-speech-generation.git
cd workflow-elevenlabs-elevenlabs-python-text-to-speech-generation
pip install -r requirements.txt
```

### Set your API key

```bash
export ELEVENLABS_API_KEY="your-api-key-here"
```

### Basic Usage

```bash
# Generate speech and save to a file
python scripts/generate.py --text "Hello, welcome to ElevenLabs!" --output output/hello.mp3

# Generate and play the audio
python scripts/generate.py --text "Play this directly." --play

# Use streaming mode for low-latency playback
python scripts/generate.py --text "Streaming is faster." --mode stream --play

# Read text from a file
python scripts/generate.py --text-file article.txt --output output/article.mp3
```

---

## Project Structure

```
workflow-elevenlabs-elevenlabs-python-text-to-speech-generation/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml            # Default configuration (voice, model, output settings)
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── loader.py           # YAML config loading and CLI override merging
│   ├── tts/
│   │   ├── __init__.py
│   │   ├── client.py           # ElevenLabs client initialization
│   │   └── generator.py        # Batch and streaming audio generation
│   ├── voices/
│   │   ├── __init__.py
│   │   └── selector.py         # Voice discovery, search, and ID resolution
│   └── audio/
│       ├── __init__.py
│       └── output.py           # Save, play, and stream audio utilities
├── scripts/
│   ├── generate.py             # Main entry point — full TTS pipeline
│   └── list_voices.py          # Utility to browse available voices
├── examples/
│   ├── basic_usage.py          # Minimal generate-and-save example
│   ├── streaming_playback.py   # Low-latency streaming example
│   └── multilingual.py         # Multi-language generation example
└── tests/
    ├── __init__.py
    └── test_config.py          # Config loading tests
```

**Why this structure?** The workflow is an API integration pipeline, so it is organized by responsibility: `tts/` handles client and generation, `voices/` handles discovery and selection, `audio/` handles output, and `config/` handles settings. `scripts/` provides CLI entry points, and `examples/` shows common use patterns.

---

## Configuration

All settings live in `config/default.yaml` and can be overridden with CLI flags. CLI flags always take precedence.

### Key Parameters

| Parameter | CLI Flag | Description | Default |
|-----------|----------|-------------|---------|
| `client.api_key` | `--api-key` | ElevenLabs API key | `ELEVENLABS_API_KEY` env var |
| `voice.voice_id` | `--voice-id` | Explicit voice ID | `null` (search by name) |
| `voice.search_name` | `--voice-name` | Search voices by name | `"Sarah"` |
| `model.model_id` | `--model-id` | TTS model identifier | `"eleven_multilingual_v2"` |
| `output.format` | `--format` | Audio encoding format | `"mp3_44100_128"` |
| `output.file` | `--output` | Save path for generated audio | `"output/speech.mp3"` |
| `generation.mode` | `--mode` | `batch` or `stream` | `"batch"` |
| `generation.language_code` | `--language` | ISO language code | `null` |
| `generation.seed` | `--seed` | Seed for reproducibility | `null` |

### Available Models

| Model ID | Best For | Languages | Notes |
|----------|----------|-----------|-------|
| `eleven_v3` | Highest quality, dramatic delivery | 70+ | Natural multi-speaker dialogue |
| `eleven_multilingual_v2` | Stable, accurate accents | 29 | Good general-purpose choice |
| `eleven_flash_v2_5` | Real-time / low-latency apps | 29 | 50% lower cost |
| `eleven_turbo_v2_5` | Balanced quality and speed | 29 | Developer-friendly |

### Output Formats

| Format | Description |
|--------|-------------|
| `mp3_22050_32` | MP3, 22.05 kHz, 32 kbps |
| `mp3_44100_64` | MP3, 44.1 kHz, 64 kbps |
| `mp3_44100_128` | MP3, 44.1 kHz, 128 kbps (default) |
| `mp3_44100_192` | MP3, 44.1 kHz, 192 kbps (Creator tier+) |
| `pcm_16000` | Raw PCM, 16 kHz |
| `pcm_44100` | Raw PCM, 44.1 kHz (Pro tier+) |
| `ulaw_8000` | mu-law, 8 kHz (Twilio compatible) |

---

## Detailed Usage

### Step-by-step Guide

The workflow follows five steps, all handled automatically by `scripts/generate.py`:

1. **Client Initialization** — Authenticates with the ElevenLabs API using your API key
2. **Voice Selection** — Resolves a voice by ID or searches by name
3. **Model Selection** — Picks the TTS model and output format from config
4. **Audio Generation** — Calls the TTS API in batch or streaming mode
5. **Audio Output** — Saves to file, plays through speakers, or streams via mpv

### Discover Voices

```bash
# List all available voices
python scripts/list_voices.py

# Search by name
python scripts/list_voices.py --search "Rachel"

# Filter by type
python scripts/list_voices.py --type default --limit 50
```

### Advanced Options

```bash
# Specify all options explicitly
python scripts/generate.py \
    --text "Full control over every parameter." \
    --api-key "sk-..." \
    --voice-id "JBFqnCBsd6RMkjVDRZzb" \
    --model-id eleven_v3 \
    --format mp3_44100_192 \
    --language en \
    --seed 42 \
    --output output/precise.mp3

# Use a custom config file
python scripts/generate.py --config config/my_custom.yaml --text "Custom settings."
```

### Programmatic Usage

```python
from src.tts import create_client, generate_batch
from src.voices import resolve_voice_id
from src.audio import save_audio

client = create_client()
voice_id = resolve_voice_id(client, voice_name="Sarah")

audio = generate_batch(
    client=client,
    text="Hello from Python!",
    voice_id=voice_id,
    model_id="eleven_multilingual_v2",
)
save_audio(audio, "output/hello.mp3")
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses standard Python conventions with type hints on all function signatures. Format with your preferred tool (e.g., `black`, `ruff`).

---

## References

- [ElevenLabs Python SDK](https://github.com/elevenlabs/elevenlabs-python) — official SDK this workflow is built on
- [ElevenLabs API Reference](https://elevenlabs.io/docs/api-reference) — full API documentation
- [ElevenLabs Models](https://elevenlabs.io/docs/models) — model comparison and capabilities
- [ElevenLabs Voice Library](https://elevenlabs.io/voice-library) — browse and preview voices

---

## License

MIT
