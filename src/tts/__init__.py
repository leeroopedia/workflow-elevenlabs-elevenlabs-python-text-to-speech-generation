"""Text-to-speech client initialization and generation."""

from .client import create_client
from .generator import generate_batch, generate_stream

__all__ = ["create_client", "generate_batch", "generate_stream"]
