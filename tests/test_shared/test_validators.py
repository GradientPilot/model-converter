"""Tests for file validation utilities."""
import pytest
from pathlib import Path
from converter.shared.validators import (
    validate_ckpt_file,
    validate_yaml_file,
    validate_qwen_model_dir,
)
from converter.shared.types import ValidationResult


class TestValidateCkptFile:
    """Tests for validate_ckpt_file."""

    def test_none_path_returns_invalid(self):
        """Test None path returns invalid result."""
        result = validate_ckpt_file(None)
        assert result.is_valid is False
        assert "No file path" in result.message

    def test_nonexistent_file_returns_invalid(self, tmp_path):
        """Test non-existent file returns invalid."""
        fake_path = tmp_path / "nonexistent.ckpt"
        result = validate_ckpt_file(fake_path)
        assert result.is_valid is False
        assert "does not exist" in result.message

    def test_wrong_extension_returns_invalid(self, tmp_path):
        """Test wrong extension returns invalid."""
        wrong_file = tmp_path / "model.txt"
        wrong_file.write_text("test")
        result = validate_ckpt_file(wrong_file)
        assert result.is_valid is False
        assert ".ckpt" in result.message

    def test_valid_ckpt_file_returns_valid(self, tmp_path):
        """Test valid .ckpt file returns valid."""
        ckpt_file = tmp_path / "model.ckpt"
        ckpt_file.write_bytes(b"fake checkpoint data")
        result = validate_ckpt_file(ckpt_file)
        assert result.is_valid is True
        assert result.path == ckpt_file

    def test_ckpt_extension_case_insensitive(self, tmp_path):
        """Test .CKPT extension is also valid."""
        ckpt_file = tmp_path / "model.CKPT"
        ckpt_file.write_bytes(b"fake checkpoint data")
        result = validate_ckpt_file(ckpt_file)
        assert result.is_valid is True


class TestValidateYamlFile:
    """Tests for validate_yaml_file."""

    def test_none_path_returns_invalid(self):
        """Test None path returns invalid."""
        result = validate_yaml_file(None)
        assert result.is_valid is False
        assert "No file path" in result.message

    def test_nonexistent_file_returns_invalid(self, tmp_path):
        """Test non-existent file returns invalid."""
        fake_path = tmp_path / "nonexistent.yaml"
        result = validate_yaml_file(fake_path)
        assert result.is_valid is False
        assert "does not exist" in result.message

    def test_valid_yaml_file_returns_valid(self, tmp_path):
        """Test valid .yaml file returns valid."""
        yaml_file = tmp_path / "config.yaml"
        yaml_file.write_text("key: value")
        result = validate_yaml_file(yaml_file)
        assert result.is_valid is True

    def test_valid_yml_file_returns_valid(self, tmp_path):
        """Test valid .yml file returns valid."""
        yml_file = tmp_path / "config.yml"
        yml_file.write_text("key: value")
        result = validate_yaml_file(yml_file)
        assert result.is_valid is True

    def test_wrong_extension_returns_invalid(self, tmp_path):
        """Test wrong extension returns invalid."""
        txt_file = tmp_path / "config.txt"
        txt_file.write_text("key: value")
        result = validate_yaml_file(txt_file)
        assert result.is_valid is False
        assert ".yaml" in result.message or ".yml" in result.message


class TestValidateQwenModelDir:
    """Tests for validate_qwen_model_dir."""

    def test_none_path_returns_invalid(self):
        """Test None path returns invalid."""
        result = validate_qwen_model_dir(None)
        assert result.is_valid is False
        assert "No directory path" in result.message

    def test_nonexistent_dir_returns_invalid(self, tmp_path):
        """Test non-existent directory returns invalid."""
        fake_dir = tmp_path / "nonexistent"
        result = validate_qwen_model_dir(fake_dir)
        assert result.is_valid is False
        assert "does not exist" in result.message

    def test_file_not_dir_returns_invalid(self, tmp_path):
        """Test file path (not directory) returns invalid."""
        file_path = tmp_path / "file.txt"
        file_path.write_text("test")
        result = validate_qwen_model_dir(file_path)
        assert result.is_valid is False
        assert "Not a directory" in result.message

    def test_missing_config_json_returns_invalid(self, tmp_path):
        """Test missing config.json returns invalid."""
        model_dir = tmp_path / "model"
        model_dir.mkdir()
        safetensors = model_dir / "model-00001-of-00001.safetensors"
        safetensors.write_bytes(b"test")
        result = validate_qwen_model_dir(model_dir)
        assert result.is_valid is False
        assert "config.json" in result.message

    def test_missing_safetensors_returns_invalid(self, tmp_path):
        """Test missing safetensors files returns invalid."""
        model_dir = tmp_path / "model"
        model_dir.mkdir()
        config = model_dir / "config.json"
        config.write_text("{}")
        result = validate_qwen_model_dir(model_dir)
        assert result.is_valid is False
        assert "safetensors" in result.message

    def test_valid_model_dir_returns_valid(self, tmp_path):
        """Test valid model directory returns valid."""
        model_dir = tmp_path / "model"
        model_dir.mkdir()
        config = model_dir / "config.json"
        config.write_text("{}")
        safetensors = model_dir / "model-00001-of-00001.safetensors"
        safetensors.write_bytes(b"test")
        result = validate_qwen_model_dir(model_dir)
        assert result.is_valid is True
        assert result.path == model_dir

    def test_valid_model_dir_with_consolidated_safetensors(self, tmp_path):
        """Test valid model directory with model.safetensors."""
        model_dir = tmp_path / "model"
        model_dir.mkdir()
        config = model_dir / "config.json"
        config.write_text("{}")
        safetensors = model_dir / "model.safetensors"
        safetensors.write_bytes(b"test")
        result = validate_qwen_model_dir(model_dir)
        assert result.is_valid is True
