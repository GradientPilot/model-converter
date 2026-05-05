"""File and directory validation utilities."""
from pathlib import Path

from converter.shared.types import ValidationResult


def validate_ckpt_file(path: Path | None) -> ValidationResult:
    """
    Validate a PyTorch checkpoint file.

    Args:
        path: Path to the checkpoint file

    Returns:
        ValidationResult with is_valid=True if valid, False otherwise
    """
    if path is None:
        return ValidationResult(is_valid=False, message="No file path provided")

    if not path.exists():
        return ValidationResult(
            is_valid=False, message=f"File does not exist: {path}", path=path
        )

    if not path.is_file():
        return ValidationResult(
            is_valid=False, message=f"Not a file: {path}", path=path
        )

    if path.suffix.lower() != ".ckpt":
        return ValidationResult(
            is_valid=False,
            message=f"Expected .ckpt file, got: {path.suffix}",
            path=path,
        )

    # Check readable and non-empty
    try:
        if not path.stat().st_size > 0:
            return ValidationResult(
                is_valid=False, message=f"File is empty: {path}", path=path
            )
    except OSError:
        return ValidationResult(
            is_valid=False, message=f"File is not readable: {path}", path=path
        )

    return ValidationResult(is_valid=True, message="Valid checkpoint file", path=path)


def validate_yaml_file(path: Path | None) -> ValidationResult:
    """
    Validate a YAML configuration file.

    Args:
        path: Path to the YAML file

    Returns:
        ValidationResult with is_valid=True if valid, False otherwise
    """
    if path is None:
        return ValidationResult(is_valid=False, message="No file path provided")

    if not path.exists():
        return ValidationResult(
            is_valid=False, message=f"File does not exist: {path}", path=path
        )

    if not path.is_file():
        return ValidationResult(
            is_valid=False, message=f"Not a file: {path}", path=path
        )

    if path.suffix.lower() not in (".yaml", ".yml"):
        return ValidationResult(
            is_valid=False,
            message=f"Expected .yaml or .yml file, got: {path.suffix}",
            path=path,
        )

    return ValidationResult(is_valid=True, message="Valid YAML file", path=path)


def validate_qwen_model_dir(path: Path | None) -> ValidationResult:
    """
    Validate a Qwen model directory.

    Checks that the directory contains:
    - config.json
    - At least one model-*.safetensors file or model.safetensors

    Args:
        path: Path to the model directory

    Returns:
        ValidationResult with is_valid=True if valid, False otherwise
    """
    if path is None:
        return ValidationResult(is_valid=False, message="No directory path provided")

    if not path.exists():
        return ValidationResult(
            is_valid=False, message=f"Directory does not exist: {path}", path=path
        )

    if not path.is_dir():
        return ValidationResult(
            is_valid=False, message=f"Not a directory: {path}", path=path
        )

    # Check for config.json
    config_path = path / "config.json"
    if not config_path.exists():
        return ValidationResult(
            is_valid=False, message=f"Missing config.json in {path}", path=path
        )

    # Check for model-*.safetensors files
    safetensors_files = list(path.glob("model-*.safetensors"))
    if not safetensors_files:
        # Also check for consolidated model.safetensors
        if not (path / "model.safetensors").exists():
            return ValidationResult(
                is_valid=False,
                message=f"No model-*.safetensors or model.safetensors found in {path}",
                path=path,
            )

    return ValidationResult(
        is_valid=True, message="Valid Qwen model directory", path=path
    )
