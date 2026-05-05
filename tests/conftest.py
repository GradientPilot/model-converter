"""Pytest fixtures for model converter tests."""
import pytest
from pathlib import Path

# Fixtures directory
FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_yaml_path() -> Path:
    """Path to sample BSR config YAML file."""
    return FIXTURES_DIR / "sample_config.yaml"


@pytest.fixture
def sample_qwen_dir() -> Path:
    """Path to sample Qwen model directory."""
    return FIXTURES_DIR / "sample_qwen_model"


@pytest.fixture
def temp_output_dir(tmp_path: Path) -> Path:
    """Temporary directory for output files."""
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    return output_dir


@pytest.fixture
def sample_ckpt_path(tmp_path: Path) -> Path:
    """Create a minimal sample checkpoint file.
    
    Note: This creates a minimal file, not a real checkpoint.
    For integration tests, use real checkpoint files.
    """
    ckpt_path = tmp_path / "sample.ckpt"
    # Write minimal data (not a real checkpoint, just for file existence tests)
    ckpt_path.write_bytes(b"FAKE_CHECKPOINT_DATA")
    return ckpt_path


@pytest.fixture
def valid_bsr_inputs(sample_ckpt_path: Path, sample_yaml_path: Path) -> dict:
    """Valid inputs for BSR conversion."""
    return {
        "ckpt_path": sample_ckpt_path,
        "yaml_path": sample_yaml_path,
    }


@pytest.fixture
def valid_qwen_inputs(sample_qwen_dir: Path) -> dict:
    """Valid inputs for Qwen conversion."""
    return {
        "model_dir": sample_qwen_dir,
    }
