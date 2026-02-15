"""Tests for configuration loading."""

import argparse
import tempfile
from pathlib import Path

import yaml

from src.config.loader import load_config, merge_cli_overrides


def test_load_default_config():
    config = load_config()
    assert isinstance(config, dict)
    assert "client" in config
    assert "voice" in config
    assert "model" in config
    assert "output" in config
    assert "generation" in config


def test_load_custom_config():
    custom = {"model": {"model_id": "eleven_flash_v2_5"}, "output": {"format": "pcm_16000"}}
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        yaml.dump(custom, f)
        f.flush()
        config = load_config(f.name)

    assert config["model"]["model_id"] == "eleven_flash_v2_5"
    assert config["output"]["format"] == "pcm_16000"


def test_load_missing_config():
    config = load_config("/nonexistent/path.yaml")
    assert config == {}


def test_merge_cli_overrides():
    config = {"model": {"model_id": "eleven_multilingual_v2"}}
    args = argparse.Namespace(
        api_key=None,
        voice_id="abc123",
        voice_name=None,
        model_id="eleven_flash_v2_5",
        format=None,
        output=None,
        mode="stream",
        language=None,
        seed=42,
    )

    merged = merge_cli_overrides(config, args)
    assert merged["voice"]["voice_id"] == "abc123"
    assert merged["model"]["model_id"] == "eleven_flash_v2_5"
    assert merged["generation"]["mode"] == "stream"
    assert merged["generation"]["seed"] == 42
