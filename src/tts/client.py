"""
ElevenLabs client initialization.

Creates and configures an authenticated ``ElevenLabs`` client instance
using the provided API key (or the ``ELEVENLABS_API_KEY`` environment
variable).
"""

import logging
import os
from typing import Any, Dict, Optional

from elevenlabs import ElevenLabs

logger = logging.getLogger(__name__)


def create_client(
    api_key: Optional[str] = None,
    timeout: Optional[float] = None,
) -> ElevenLabs:
    """Initialize the ElevenLabs API client.

    Args:
        api_key: ElevenLabs API key. When *None*, the
            ``ELEVENLABS_API_KEY`` environment variable is used.
        timeout: Request timeout in seconds. Defaults to 240.

    Returns:
        Configured ``ElevenLabs`` client instance.

    Raises:
        ValueError: If no API key is available.
    """
    resolved_key = api_key or os.getenv("ELEVENLABS_API_KEY")
    if not resolved_key:
        raise ValueError(
            "An API key is required. Set the ELEVENLABS_API_KEY environment "
            "variable or pass --api-key on the command line."
        )

    kwargs: Dict[str, Any] = {"api_key": resolved_key}
    if timeout is not None:
        kwargs["timeout"] = timeout

    client = ElevenLabs(**kwargs)
    logger.info("ElevenLabs client initialized (timeout=%ss)", timeout or 240)
    return client
