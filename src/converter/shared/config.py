"""Configuration constants for model converter."""
from pathlib import Path

# Project root directory (3 levels up from this file: shared -> converter -> src -> project_root)
PROJECT_ROOT: Path = Path(__file__).parent.parent.parent.parent

# Path constants
LLAMA_QUANTIZE_PATH: Path = PROJECT_ROOT / "bin" / "llama-quantize.exe"
QWEN_SCRIPTS_DIR: Path = PROJECT_ROOT / "src" / "converter" / "qwen" / "steps"
BSR_CONVERT_MODULE: str = "converter.bsr.convert"

# BSR quantization options for UI
BSR_QUANTIZATION_OPTIONS: list[tuple[str, str]] = [
    ("FP32 (No Quantization)", "fp32"),
    ("FP16 (Half Precision)", "fp16"),
    ("Q8_0 (8-bit)", "q8_0"),
    ("Q4_0 (4-bit)", "q4_0"),
    ("Q4_1 (4-bit with bias)", "q4_1"),
    ("Q5_0 (5-bit)", "q5_0"),
    ("Q5_1 (5-bit with bias)", "q5_1"),
]

# Qwen quantization options for UI
QWEN_QUANTIZATION_OPTIONS: list[tuple[str, str]] = [
    ("FP32 (No Quantization)", "fp32"),
    ("FP16 (Half Precision)", "fp16"),
    ("INT8 (8-bit Integer)", "int8"),
    ("INT4 (4-bit Integer)", "int4"),
]
