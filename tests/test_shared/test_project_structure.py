"""Test that project structure is correctly set up."""
from pathlib import Path
import pytest

PROJECT_ROOT = Path(__file__).parent.parent.parent


def test_src_structure_exists():
    """Test that src/converter directory exists."""
    assert (PROJECT_ROOT / "src" / "converter").is_dir()


def test_core_module_exists():
    """Test that workers module exists."""
    assert (PROJECT_ROOT / "src" / "converter" / "workers").is_dir()
    assert (PROJECT_ROOT / "src" / "converter" / "workers" / "__init__.py").is_file()


def test_ui_module_exists():
    """Test that UI module exists."""
    assert (PROJECT_ROOT / "src" / "converter" / "ui").is_dir()
    assert (PROJECT_ROOT / "src" / "converter" / "ui" / "__init__.py").is_file()


def test_converters_module_exists():
    """Test that bsr and qwen modules exist."""
    assert (PROJECT_ROOT / "src" / "converter" / "bsr").is_dir()
    assert (PROJECT_ROOT / "src" / "converter" / "qwen").is_dir()


def test_bsr_converter_exists():
    """Test that BSR converter exists."""
    bsr_path = PROJECT_ROOT / "src" / "converter" / "bsr" / "convert.py"
    assert bsr_path.is_file(), f"BSR converter not found at {bsr_path}"


def test_qwen_converters_exist():
    """Test that Qwen converter scripts exist."""
    qwen_dir = PROJECT_ROOT / "src" / "converter" / "qwen" / "steps"
    assert qwen_dir.is_dir(), f"Qwen converter directory not found at {qwen_dir}"

    expected_scripts = [
        "00-export-mel-filters.py",
        "01-asr-encoder-frontend.py",
        "02-asr-encoder-backend.py",
        "03-optimize-asr-encoder.py",
        "04-quantize-asr-encoder.py",
        "05-export-asr-decoder-hf.py",
        "06-convert-asr-decoder-gguf.py",
        "07-quantize-asr-decoder-gguf.py",
        "11-export-aligner-encoder-frontend.py",
        "12-export-aligner-encoder-backend.py",
        "13-optimize-aligner-encoder.py",
        "14-quantize-aligner-encoder.py",
        "15-export-aligner-decoder-hf.py",
        "16-convert-aligner-decoder-gguf.py",
        "17-quantize-aligner-decoder-gguf.py",
    ]
    for script in expected_scripts:
        script_path = qwen_dir / script
        assert script_path.is_file(), f"Script not found: {script_path}"


def test_bin_llama_quantize_exists():
    """Test that llama-quantize.exe exists in bin."""
    quantize_path = PROJECT_ROOT / "bin" / "llama-quantize.exe"
    assert quantize_path.is_file(), f"llama-quantize.exe not found at {quantize_path}"


def test_tests_directory_exists():
    """Test that tests directory exists."""
    assert (PROJECT_ROOT / "tests").is_dir()
    assert (PROJECT_ROOT / "tests" / "__init__.py").is_file()


def test_pyproject_toml_exists():
    """Test that pyproject.toml exists."""
    assert (PROJECT_ROOT / "pyproject.toml").is_file()


def test_all_package_inits_exist():
    """Test that all __init__.py files exist."""
    init_files = [
        PROJECT_ROOT / "src" / "converter" / "__init__.py",
        PROJECT_ROOT / "src" / "converter" / "workers" / "__init__.py",
        PROJECT_ROOT / "src" / "converter" / "ui" / "__init__.py",
        PROJECT_ROOT / "src" / "converter" / "shared" / "__init__.py",
        PROJECT_ROOT / "src" / "converter" / "bsr" / "__init__.py",
        PROJECT_ROOT / "src" / "converter" / "qwen" / "__init__.py",
        PROJECT_ROOT / "tests" / "__init__.py",
    ]
    for init_file in init_files:
        assert init_file.is_file(), f"Missing __init__.py: {init_file}"
