# coding=utf-8
"""Export configuration for Qwen3-ASR model conversion.

This module provides paths for model export operations.
Paths are read from environment variables set by QwenWorker.
"""
import os
from pathlib import Path

# Model directory - read from environment variable
ASR_MODEL_DIR = Path(os.environ.get("MODEL_PATH", ""))

# Export output directory - read from environment variable
EXPORT_DIR = Path(os.environ.get("OUTPUT_DIR", ""))

# Quantization type
QUANTIZATION = os.environ.get("QUANTIZATION", "int4")

# Llama quantize binary path
LLAMA_QUANTIZE_PATH = Path(os.environ.get("LLAMA_QUANTIZE_PATH", ""))

# Additional paths used by scripts
ALIGNER_MODEL_DIR = ASR_MODEL_DIR  # Same as ASR for now
