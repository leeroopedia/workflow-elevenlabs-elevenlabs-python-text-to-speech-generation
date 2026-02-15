#!/usr/bin/env python3
"""
List available ElevenLabs voices.

Utility script to discover voice IDs and names for use with the
TTS generation workflow.

Usage:
    python scripts/list_voices.py
    python scripts/list_voices.py --search "Sarah"
    python scripts/list_voices.py --type default --limit 50
"""

import argparse
import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.tts import create_client
from src.voices import list_voices

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="List available ElevenLabs voices.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--api-key", type=str, help="ElevenLabs API key.")
    parser.add_argument("--search", type=str, help="Filter by name/description/labels.")
    parser.add_argument("--type", dest="voice_type", type=str, help="Filter by voice type.")
    parser.add_argument("--limit", type=int, default=20, help="Max results (default: 20).")
    args = parser.parse_args()

    client = create_client(api_key=args.api_key)
    voices = list_voices(
        client,
        search=args.search,
        voice_type=args.voice_type,
        page_size=args.limit,
    )

    if not voices:
        print("No voices found.")
        sys.exit(0)

    print(f"\n{'Voice ID':<30} {'Name':<25} {'Category'}")
    print("-" * 75)
    for v in voices:
        print(f"{v['voice_id']:<30} {v['name']:<25} {v.get('category', 'N/A')}")
    print(f"\nTotal: {len(voices)} voices")


if __name__ == "__main__":
    main()
