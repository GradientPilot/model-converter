"""Tests for type definitions."""
import pytest
from pathlib import Path


def test_bsr_quantization_type_values():
    """Test BSR quantization type enum values."""
    from converter.shared.types import BSRQuantizationType

    assert BSRQuantizationType.FP32.value == "fp32"
    assert BSRQuantizationType.FP16.value == "fp16"
    assert BSRQuantizationType.Q8_0.value == "q8_0"
    assert BSRQuantizationType.Q4_0.value == "q4_0"
    assert BSRQuantizationType.Q4_1.value == "q4_1"
    assert BSRQuantizationType.Q5_0.value == "q5_0"
    assert BSRQuantizationType.Q5_1.value == "q5_1"


def test_qwen_quantization_type_values():
    """Test Qwen quantization type enum values."""
    from converter.shared.types import QwenQuantizationType

    assert QwenQuantizationType.FP32.value == "fp32"
    assert QwenQuantizationType.FP16.value == "fp16"
    assert QwenQuantizationType.INT8.value == "int8"
    assert QwenQuantizationType.INT4.value == "int4"


def test_bsr_quantization_is_string():
    """Test BSR quantization types are strings."""
    from converter.shared.types import BSRQuantizationType

    assert isinstance(BSRQuantizationType.FP32.value, str)


def test_qwen_quantization_is_string():
    """Test Qwen quantization types are strings."""
    from converter.shared.types import QwenQuantizationType

    assert isinstance(QwenQuantizationType.FP32.value, str)


def test_validation_result_dataclass():
    """Test ValidationResult dataclass."""
    from converter.shared.types import ValidationResult

    result = ValidationResult(is_valid=True, message="Valid file")
    assert result.is_valid is True
    assert result.message == "Valid file"
    assert result.path is None


def test_validation_result_with_path():
    """Test ValidationResult with path."""
    from converter.shared.types import ValidationResult

    test_path = Path("/test/path")
    result = ValidationResult(is_valid=False, message="File not found", path=test_path)
    assert result.is_valid is False
    assert result.path == test_path


def test_conversion_result_dataclass():
    """Test ConversionResult dataclass."""
    from converter.shared.types import ConversionResult

    result = ConversionResult(success=True, message="Conversion complete")
    assert result.success is True
    assert result.message == "Conversion complete"
    assert result.output_path is None
    assert result.error is None


def test_conversion_result_with_output():
    """Test ConversionResult with output path."""
    from converter.shared.types import ConversionResult

    output_path = Path("/output/model.gguf")
    result = ConversionResult(
        success=True,
        output_path=output_path,
        message="Conversion complete"
    )
    assert result.success is True
    assert result.output_path == output_path


def test_conversion_result_with_error():
    """Test ConversionResult with error."""
    from converter.shared.types import ConversionResult

    result = ConversionResult(
        success=False,
        error="Conversion failed"
    )
    assert result.success is False
    assert result.error == "Conversion failed"
