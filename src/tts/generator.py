"""
Audio generation via the ElevenLabs text-to-speech API.

Supports both batch (full audio) and streaming (progressive chunk)
generation modes.
"""

import logging
from typing import Any, Dict, Iterator, Optional

from elevenlabs import ElevenLabs

logger = logging.getLogger(__name__)


def _build_voice_settings(settings_cfg: Dict[str, Any]) -> Optional[Any]:
    """Build a VoiceSettings object from config values, if any are set.

    Returns *None* when all values are *None*, letting the API use
    the voice's stored defaults.
    """
    from elevenlabs.types import VoiceSettings

    filtered = {k: v for k, v in settings_cfg.items() if v is not None}
    if not filtered:
        return None
    return VoiceSettings(**filtered)


def generate_batch(
    client: ElevenLabs,
    text: str,
    voice_id: str,
    model_id: str = "eleven_multilingual_v2",
    output_format: str = "mp3_44100_128",
    voice_settings: Optional[Dict[str, Any]] = None,
    language_code: Optional[str] = None,
    seed: Optional[int] = None,
) -> Iterator[bytes]:
    """Generate audio in batch mode (full audio returned as an iterator of bytes).

    Args:
        client: Authenticated ElevenLabs client.
        text: The text to synthesize.
        voice_id: Target voice identifier.
        model_id: TTS model identifier.
        output_format: Audio encoding format.
        voice_settings: Optional voice parameter overrides.
        language_code: ISO language code hint.
        seed: Random seed for reproducibility.

    Returns:
        Iterator of audio byte chunks.
    """
    kwargs: Dict[str, Any] = {
        "text": text,
        "model_id": model_id,
        "output_format": output_format,
    }
    if voice_settings:
        kwargs["voice_settings"] = _build_voice_settings(voice_settings)
    if language_code:
        kwargs["language_code"] = language_code
    if seed is not None:
        kwargs["seed"] = seed

    logger.info(
        "Generating audio (batch) — voice=%s, model=%s, format=%s, text_length=%d",
        voice_id, model_id, output_format, len(text),
    )
    return client.text_to_speech.convert(voice_id, **kwargs)


def generate_stream(
    client: ElevenLabs,
    text: str,
    voice_id: str,
    model_id: str = "eleven_multilingual_v2",
    output_format: str = "mp3_44100_128",
    voice_settings: Optional[Dict[str, Any]] = None,
    language_code: Optional[str] = None,
    seed: Optional[int] = None,
) -> Iterator[bytes]:
    """Generate audio in streaming mode (chunks yielded progressively).

    Args:
        client: Authenticated ElevenLabs client.
        text: The text to synthesize.
        voice_id: Target voice identifier.
        model_id: TTS model identifier.
        output_format: Audio encoding format.
        voice_settings: Optional voice parameter overrides.
        language_code: ISO language code hint.
        seed: Random seed for reproducibility.

    Returns:
        Iterator of audio byte chunks yielded as they are generated.
    """
    kwargs: Dict[str, Any] = {
        "text": text,
        "model_id": model_id,
        "output_format": output_format,
    }
    if voice_settings:
        kwargs["voice_settings"] = _build_voice_settings(voice_settings)
    if language_code:
        kwargs["language_code"] = language_code
    if seed is not None:
        kwargs["seed"] = seed

    logger.info(
        "Generating audio (stream) — voice=%s, model=%s, format=%s, text_length=%d",
        voice_id, model_id, output_format, len(text),
    )
    return client.text_to_speech.stream(voice_id, **kwargs)
