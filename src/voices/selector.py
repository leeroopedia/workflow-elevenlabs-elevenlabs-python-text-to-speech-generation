"""
Voice discovery and selection helpers.

Provides utilities to search, list, and resolve voices from the
ElevenLabs API so that users can pick voices by name or ID.
"""

import logging
from typing import Any, Dict, List, Optional

from elevenlabs import ElevenLabs

logger = logging.getLogger(__name__)


def list_voices(
    client: ElevenLabs,
    search: Optional[str] = None,
    voice_type: Optional[str] = None,
    page_size: int = 20,
) -> List[Dict[str, Any]]:
    """List available voices with optional filtering.

    Args:
        client: Authenticated ElevenLabs client.
        search: Filter by name, description, or labels.
        voice_type: Filter by type (``personal``, ``community``,
            ``default``, ``workspace``).
        page_size: Maximum results to return (max 100).

    Returns:
        List of voice dictionaries with ``voice_id``, ``name``, and
        ``category`` keys.
    """
    kwargs: Dict[str, Any] = {"page_size": page_size}
    if search:
        kwargs["search"] = search
    if voice_type:
        kwargs["voice_type"] = voice_type

    response = client.voices.search(**kwargs)
    voices = []
    for voice in response.voices:
        voices.append({
            "voice_id": voice.voice_id,
            "name": voice.name,
            "category": getattr(voice, "category", None),
        })
    logger.info("Found %d voices matching criteria", len(voices))
    return voices


def find_voice_by_name(client: ElevenLabs, name: str) -> Optional[str]:
    """Search for a voice by name and return its ID.

    Args:
        client: Authenticated ElevenLabs client.
        name: Voice name to search for (case-insensitive partial match).

    Returns:
        The ``voice_id`` of the first matching voice, or *None* if no
        match is found.
    """
    voices = list_voices(client, search=name, page_size=5)
    if not voices:
        logger.warning("No voice found matching '%s'", name)
        return None

    voice_id = voices[0]["voice_id"]
    logger.info(
        "Resolved voice name '%s' -> %s (%s)",
        name, voice_id, voices[0]["name"],
    )
    return voice_id


def resolve_voice_id(
    client: ElevenLabs,
    voice_id: Optional[str] = None,
    voice_name: Optional[str] = None,
) -> str:
    """Resolve a voice ID from explicit ID or name search.

    Tries ``voice_id`` first; if not set, searches by ``voice_name``.
    Falls back to searching for "Sarah" as a sensible default.

    Args:
        client: Authenticated ElevenLabs client.
        voice_id: Explicit voice ID.
        voice_name: Voice name to search for.

    Returns:
        A valid voice ID string.

    Raises:
        ValueError: If no voice can be resolved.
    """
    if voice_id:
        logger.info("Using explicit voice_id: %s", voice_id)
        return voice_id

    search_term = voice_name or "Sarah"
    resolved = find_voice_by_name(client, search_term)
    if resolved:
        return resolved

    raise ValueError(
        f"Could not resolve a voice. Searched for '{search_term}'. "
        "Please provide a valid --voice-id or --voice-name."
    )
