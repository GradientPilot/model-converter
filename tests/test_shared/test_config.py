"""Tests for config constants."""
import pytest
from pathlib import Path


def test_project_root_is_directory():
    """Test PROJECT_ROOT is a valid directory."""
    from converter.shared.config import PROJECT_ROOT

    assert PROJECT_ROOT.is_dir()


def test_llama_quantize_path_structure():
    """Test LLAMA_QUANTIZE_PATH points to correct location."""
    from converter.shared.config import LLAMA_QUANTIZE_PATH

    assert LLAMA_QUANTIZE_PATH.name == "llama-quantize.exe"
    assert LLAMA_QUANTIZE_PATH.parent.name == "bin"


def test_qwen_scripts_dir_structure():
    """Test QWEN_SCRIPTS_DIR points to correct location."""
    from converter.shared.config import QWEN_SCRIPTS_DIR

    assert QWEN_SCRIPTS_DIR.name == "steps"
    assert QWEN_SCRIPTS_DIR.parent.name == "qwen"


def test_bsr_convert_module():
    """Test BSR_CONVERT_MODULE is correct."""
    from converter.shared.config import BSR_CONVERT_MODULE

    assert BSR_CONVERT_MODULE == "converter.bsr.convert"


def test_bsr_quantization_options():
    """Test BSR quantization options list."""
    from converter.shared.config import BSR_QUANTIZATION_OPTIONS

    assert len(BSR_QUANTIZATION_OPTIONS) == 7
    assert all(isinstance(opt, tuple) for opt in BSR_QUANTIZATION_OPTIONS)
    assert all(len(opt) == 2 for opt in BSR_QUANTIZATION_OPTIONS)


def test_qwen_quantization_options():
    """Test Qwen quantization options list."""
    from converter.shared.config import QWEN_QUANTIZATION_OPTIONS

    assert len(QWEN_QUANTIZATION_OPTIONS) == 4
    assert all(isinstance(opt, tuple) for opt in QWEN_QUANTIZATION_OPTIONS)
    assert all(len(opt) == 2 for opt in QWEN_QUANTIZATION_OPTIONS)


def test_bsr_quantization_options_values():
    """Test BSR quantization options contain expected values."""
    from converter.shared.config import BSR_QUANTIZATION_OPTIONS

    values = [opt[1] for opt in BSR_QUANTIZATION_OPTIONS]
    assert "fp32" in values
    assert "fp16" in values
    assert "q8_0" in values
    assert "q4_0" in values


def test_qwen_quantization_options_values():
    """Test Qwen quantization options contain expected values."""
    from converter.shared.config import QWEN_QUANTIZATION_OPTIONS

    values = [opt[1] for opt in QWEN_QUANTIZATION_OPTIONS]
    assert "fp32" in values
    assert "fp16" in values
    assert "int8" in values
    assert "int4" in values
