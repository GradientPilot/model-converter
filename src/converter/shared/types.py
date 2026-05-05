"""Type definitions for model converter."""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class BSRQuantizationType(str, Enum):
    """Quantization types for BSRoformer models."""

    FP32 = "fp32"
    FP16 = "fp16"
    Q8_0 = "q8_0"
    Q4_0 = "q4_0"
    Q4_1 = "q4_1"
    Q5_0 = "q5_0"
    Q5_1 = "q5_1"


class QwenQuantizationType(str, Enum):
    """Quantization types for Qwen3-ASR models."""

    FP32 = "fp32"
    FP16 = "fp16"
    INT8 = "int8"
    INT4 = "int4"


@dataclass
class ValidationResult:
    """Result of file/directory validation."""

    is_valid: bool
    message: str
    path: Path | None = None


@dataclass
class ConversionResult:
    """Result of model conversion."""

    success: bool
    output_path: Path | None = None
    message: str = ""
    error: str | None = None
