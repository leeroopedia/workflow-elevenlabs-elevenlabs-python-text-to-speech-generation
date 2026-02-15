"""
Audio output utilities.

Wraps the ElevenLabs SDK ``play``, ``save``, and ``stream`` helpers
with logging and path management.
"""

import logging
from pathlib import Path
from typing import Iterator, Union

from elevenlabs import play, save, stream

logger = logging.getLogger(__name__)


def save_audio(
    audio: Union[bytes, Iterator[bytes]],
    filepath: str,
) -> Path:
    """Save audio data to a file.

    Creates parent directories if they don't exist.

    Args:
        audio: Raw audio bytes or an iterator of byte chunks.
        filepath: Destination file path.

    Returns:
        Resolved ``Path`` to the saved file.
    """
    output_path = Path(filepath)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    save(audio, str(output_path))
    logger.info("Audio saved to %s", output_path)
    return output_path


def play_audio(audio: Union[bytes, Iterator[bytes]], use_ffmpeg: bool = True) -> None:
    """Play audio through the system speakers.

    Requires ``ffplay`` (from ffmpeg) when *use_ffmpeg* is True, or
    ``sounddevice`` + ``soundfile`` when False.

    Args:
        audio: Raw audio bytes or an iterator of byte chunks.
        use_ffmpeg: Use ffplay for playback. Defaults to True.
    """
    logger.info("Playing audio (ffmpeg=%s)...", use_ffmpeg)
    play(audio, use_ffmpeg=use_ffmpeg)
    logger.info("Playback complete")


def stream_audio(audio_stream: Iterator[bytes]) -> bytes:
    """Stream audio progressively through mpv.

    Plays audio chunks as they arrive, which reduces time-to-first-audio.
    Requires ``mpv`` to be installed.

    Args:
        audio_stream: Iterator of audio byte chunks.

    Returns:
        The complete concatenated audio as bytes.
    """
    logger.info("Streaming audio via mpv...")
    result = stream(audio_stream)
    logger.info("Streaming complete (%d bytes)", len(result))
    return result
