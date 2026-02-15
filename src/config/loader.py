"""
Configuration loader for TTS workflow.

Loads YAML config files and merges CLI overrides to produce
a unified settings dictionary.
"""

import argparse
import logging
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "config" / "default.yaml"


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load configuration from a YAML file.

    Args:
        config_path: Path to a YAML config file. Falls back to
            ``config/default.yaml`` when *None*.

    Returns:
        Parsed configuration dictionary.
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH

    if not path.exists():
        logger.warning("Config file not found at %s, using empty config", path)
        return {}

    with open(path, "r") as f:
        config = yaml.safe_load(f) or {}

    logger.info("Loaded config from %s", path)
    return config


def merge_cli_overrides(config: Dict[str, Any], args: argparse.Namespace) -> Dict[str, Any]:
    """Merge CLI argument overrides into the loaded config.

    CLI arguments take precedence over config file values. Only non-None
    CLI values are applied.

    Args:
        config: Base configuration dictionary.
        args: Parsed CLI arguments.

    Returns:
        Updated configuration dictionary.
    """
    mapping = {
        "api_key":    ("client", "api_key"),
        "voice_id":   ("voice", "voice_id"),
        "voice_name": ("voice", "search_name"),
        "model_id":   ("model", "model_id"),
        "format":     ("output", "format"),
        "output":     ("output", "file"),
        "mode":       ("generation", "mode"),
        "language":   ("generation", "language_code"),
        "seed":       ("generation", "seed"),
    }

    for cli_key, (section, key) in mapping.items():
        value = getattr(args, cli_key, None)
        if value is not None:
            config.setdefault(section, {})[key] = value

    return config
