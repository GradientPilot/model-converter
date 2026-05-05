"""Tests for pytest fixtures."""
import pytest
from pathlib import Path


def test_sample_yaml_path_fixture(sample_yaml_path: Path):
    """Test sample_yaml_path fixture."""
    assert sample_yaml_path.exists()
    assert sample_yaml_path.suffix == ".yaml"


def test_sample_qwen_dir_fixture(sample_qwen_dir: Path):
    """Test sample_qwen_dir fixture."""
    assert sample_qwen_dir.exists()
    assert sample_qwen_dir.is_dir()
    # Check for required files
    config = sample_qwen_dir / "config.json"
    assert config.exists()
    # Check for safetensors
    safetensors = list(sample_qwen_dir.glob("model-*.safetensors"))
    assert len(safetensors) > 0


def test_temp_output_dir_fixture(temp_output_dir: Path):
    """Test temp_output_dir fixture."""
    assert temp_output_dir.exists()
    assert temp_output_dir.is_dir()
    # Should be writable
    test_file = temp_output_dir / "test.txt"
    test_file.write_text("test")
    assert test_file.exists()


def test_sample_ckpt_path_fixture(sample_ckpt_path: Path):
    """Test sample_ckpt_path fixture."""
    assert sample_ckpt_path.exists()
    assert sample_ckpt_path.suffix == ".ckpt"


def test_valid_bsr_inputs_fixture(valid_bsr_inputs: dict):
    """Test valid_bsr_inputs fixture."""
    assert "ckpt_path" in valid_bsr_inputs
    assert "yaml_path" in valid_bsr_inputs
    assert valid_bsr_inputs["ckpt_path"].exists()
    assert valid_bsr_inputs["yaml_path"].exists()


def test_valid_qwen_inputs_fixture(valid_qwen_inputs: dict):
    """Test valid_qwen_inputs fixture."""
    assert "model_dir" in valid_qwen_inputs
    assert valid_qwen_inputs["model_dir"].exists()
