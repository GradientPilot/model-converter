"""Tests for Qwen3-ASR worker."""
from pathlib import Path
from unittest.mock import patch

from converter.workers.qwen import ALIGNER_SCRIPTS, ASR_SCRIPTS, QwenWorker
from converter.shared.types import QwenQuantizationType


def test_qwen_worker_init():
    """Test QwenWorker initialization."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
        quantization=QwenQuantizationType.INT4,
        model_type="asr",
    )
    assert worker.model_dir == Path("/fake/model")
    assert worker.output_dir == Path("/fake/output")
    assert worker.quantization == QwenQuantizationType.INT4
    assert worker.model_type == "asr"


def test_qwen_worker_signals_exist():
    """Test that QwenWorker has required signals."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
    )
    assert hasattr(worker, 'finished')
    assert hasattr(worker, 'error')
    assert hasattr(worker, 'log_message')
    assert hasattr(worker, 'progress_updated')


def test_asr_scripts_count():
    """Test ASR pipeline has correct number of scripts."""
    assert len(ASR_SCRIPTS) == 7


def test_aligner_scripts_count():
    """Test Aligner pipeline has correct number of scripts."""
    assert len(ALIGNER_SCRIPTS) == 8


def test_asr_scripts_names():
    """Test ASR scripts have correct names."""
    expected = [
        "01-asr-encoder-frontend.py",
        "02-asr-encoder-backend.py",
        "03-optimize-asr-encoder.py",
        "04-quantize-asr-encoder.py",
        "05-export-asr-decoder-hf.py",
        "06-convert-asr-decoder-gguf.py",
        "07-quantize-asr-decoder-gguf.py",
    ]
    assert ASR_SCRIPTS == expected


def test_aligner_scripts_names():
    """Test Aligner scripts have correct names."""
    expected = [
        "00-export-mel-filters.py",
        "11-export-aligner-encoder-frontend.py",
        "12-export-aligner-encoder-backend.py",
        "13-optimize-aligner-encoder.py",
        "14-quantize-aligner-encoder.py",
        "15-export-aligner-decoder-hf.py",
        "16-convert-aligner-decoder-gguf.py",
        "17-quantize-aligner-decoder-gguf.py",
    ]
    assert ALIGNER_SCRIPTS == expected


def test_qwen_worker_asr_pipeline():
    """Test QwenWorker runs ASR scripts only."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
        model_type="asr",
    )

    progress_calls = []
    worker.progress_updated.connect(lambda c, t: progress_calls.append((c, t)))

    with patch.object(worker, '_run_script', return_value=True):
        worker.run()

    # Should have 7 progress updates for ASR
    assert len(progress_calls) == 7
    assert progress_calls[-1] == (7, 7)


def test_qwen_worker_aligner_pipeline():
    """Test QwenWorker runs Aligner scripts only."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
        model_type="aligner",
    )

    progress_calls = []
    worker.progress_updated.connect(lambda c, t: progress_calls.append((c, t)))

    with patch.object(worker, '_run_script', return_value=True):
        worker.run()

    # Should have 8 progress updates for Aligner
    assert len(progress_calls) == 8
    assert progress_calls[-1] == (8, 8)


def test_qwen_worker_both_pipelines():
    """Test QwenWorker runs both ASR and Aligner."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
        model_type="both",
    )

    progress_calls = []
    worker.progress_updated.connect(lambda c, t: progress_calls.append((c, t)))

    with patch.object(worker, '_run_script', return_value=True):
        worker.run()

    # Should have 15 progress updates (7 ASR + 8 Aligner)
    assert len(progress_calls) == 15
    assert progress_calls[-1] == (15, 15)


def test_qwen_worker_script_failure():
    """Test QwenWorker handles script failure."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
        model_type="asr",
    )

    error_calls = []
    worker.error.connect(lambda e: error_calls.append(e))

    # Mock _run_script to fail and emit error
    def mock_fail(script_name, env):
        worker.error.emit(f"Script failed: {script_name}")
        return False

    with patch.object(worker, '_run_script', side_effect=mock_fail):
        worker.run()

    assert len(error_calls) == 1
    assert "Script failed" in error_calls[0]


def test_qwen_worker_default_quantization():
    """Test QwenWorker default quantization is INT4."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
    )
    assert worker.quantization == QwenQuantizationType.INT4


def test_qwen_worker_default_model_type():
    """Test QwenWorker default model_type is both."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
    )
    assert worker.model_type == "both"


def test_qwen_worker_finished_signal(qtbot, tmp_path):
    """Test QwenWorker emits finished signal on success."""
    worker = QwenWorker(
        model_dir=tmp_path / "model",
        output_dir=tmp_path / "output",
        model_type="asr",
    )

    finished_calls = []
    worker.finished.connect(lambda p: finished_calls.append(p))

    with patch.object(worker, '_run_script', return_value=True):
        worker.run()

    assert len(finished_calls) == 1
    assert finished_calls[0] == str(tmp_path / "output")


def test_qwen_worker_log_message_signal():
    """Test QwenWorker emits log messages."""
    worker = QwenWorker(
        model_dir=Path("/fake/model"),
        output_dir=Path("/fake/output"),
        model_type="asr",
    )

    log_calls = []
    worker.log_message.connect(lambda m: log_calls.append(m))

    # Mock _run_script to emit log messages
    def mock_run_with_logs(script_name, env):
        worker.log_message.emit(f"Running {script_name}...")
        return True

    with patch.object(worker, '_run_script', side_effect=mock_run_with_logs):
        worker.run()

    # Should have at least one log message per script (7 scripts)
    assert len(log_calls) == 7
    # Check that script names are logged
    assert any("01-asr-encoder-frontend.py" in msg for msg in log_calls)


def test_qwen_worker_environment_setup(tmp_path):
    """Test QwenWorker sets up environment correctly."""
    worker = QwenWorker(
        model_dir=tmp_path / "model",
        output_dir=tmp_path / "output",
        quantization=QwenQuantizationType.INT8,
        model_type="asr",
    )

    captured_env = {}

    def mock_run_script(script_name, env):
        captured_env.update(env)
        return True

    with patch.object(worker, '_run_script', side_effect=mock_run_script):
        worker.run()

    assert "PYTHONPATH" in captured_env
    assert "MODEL_PATH" in captured_env
    assert "OUTPUT_DIR" in captured_env
    assert "QUANTIZATION" in captured_env
    assert "LLAMA_QUANTIZE_PATH" in captured_env
    assert captured_env["QUANTIZATION"] == "int8"


def test_qwen_worker_creates_output_dir(tmp_path):
    """Test QwenWorker creates output directory if it doesn't exist."""
    output_dir = tmp_path / "new_output"

    worker = QwenWorker(
        model_dir=tmp_path / "model",
        output_dir=output_dir,
        model_type="asr",
    )

    with patch.object(worker, '_run_script', return_value=True):
        worker.run()

    assert output_dir.exists()
