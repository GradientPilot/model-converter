"""Tests for BSRoformer worker."""
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from converter.workers.bsr import BSRWorker
from converter.shared.types import BSRQuantizationType


def test_bsr_worker_init():
    """Test BSRWorker initialization."""
    worker = BSRWorker(
        ckpt_path=Path("/fake/model.ckpt"),
        yaml_path=Path("/fake/config.yaml"),
        output_path=Path("/fake/output.gguf"),
        quantization=BSRQuantizationType.Q8_0,
    )
    assert worker.ckpt_path == Path("/fake/model.ckpt")
    assert worker.yaml_path == Path("/fake/config.yaml")
    assert worker.output_path == Path("/fake/output.gguf")
    assert worker.quantization == BSRQuantizationType.Q8_0


def test_bsr_worker_init_default_quantization():
    """Test BSRWorker initialization with default quantization."""
    worker = BSRWorker(
        ckpt_path=Path("/fake/model.ckpt"),
        yaml_path=Path("/fake/config.yaml"),
        output_path=Path("/fake/output.gguf"),
    )
    assert worker.quantization == BSRQuantizationType.FP32


def test_bsr_worker_signals_exist():
    """Test that BSRWorker has required signals."""
    worker = BSRWorker(
        ckpt_path=Path("/fake/model.ckpt"),
        yaml_path=Path("/fake/config.yaml"),
        output_path=Path("/fake/output.gguf"),
    )
    # Check signals exist
    assert hasattr(worker, 'finished')
    assert hasattr(worker, 'error')
    assert hasattr(worker, 'log_message')
    assert hasattr(worker, 'progress_updated')


def test_bsr_worker_run_success():
    """Test BSRWorker run method with mocked convert."""
    worker = BSRWorker(
        ckpt_path=Path("/fake/model.ckpt"),
        yaml_path=Path("/fake/config.yaml"),
        output_path=Path("/fake/output.gguf"),
    )
    
    # Track signal emissions
    finished_calls = []
    error_calls = []
    log_calls = []
    progress_calls = []
    
    worker.finished.connect(lambda p: finished_calls.append(p))
    worker.error.connect(lambda e: error_calls.append(e))
    worker.log_message.connect(lambda m: log_calls.append(m))
    worker.progress_updated.connect(lambda c, t: progress_calls.append((c, t)))
    
    # Mock the convert function (imported locally in run())
    with patch('converter.bsr.convert.convert') as mock_convert:
        mock_convert.return_value = None
        
        worker.run()
        
        # Verify convert was called
        mock_convert.assert_called_once()
        call_kwargs = mock_convert.call_args[1]
        # Use str(Path(...)) for platform-specific path comparison
        assert Path(call_kwargs['ckpt_path']) == Path("/fake/model.ckpt")
        assert Path(call_kwargs['config_path']) == Path("/fake/config.yaml")
        assert Path(call_kwargs['output_path']) == Path("/fake/output.gguf")
        assert call_kwargs['dtype'] == 'fp32'
    
    # Verify success signal
    assert len(finished_calls) == 1
    assert Path(finished_calls[0]) == Path("/fake/output.gguf")
    assert len(error_calls) == 0
    # Verify progress signal
    assert len(progress_calls) == 1
    assert progress_calls[0] == (1, 1)


def test_bsr_worker_run_with_quantization():
    """Test BSRWorker passes correct quantization dtype."""
    worker = BSRWorker(
        ckpt_path=Path("/fake/model.ckpt"),
        yaml_path=Path("/fake/config.yaml"),
        output_path=Path("/fake/output.gguf"),
        quantization=BSRQuantizationType.Q8_0,
    )
    
    finished_calls = []
    worker.finished.connect(lambda p: finished_calls.append(p))
    
    with patch('converter.bsr.convert.convert') as mock_convert:
        mock_convert.return_value = None
        
        worker.run()
        
        call_kwargs = mock_convert.call_args[1]
        assert call_kwargs['dtype'] == 'q8_0'
    
    assert len(finished_calls) == 1


def test_bsr_worker_run_error():
    """Test BSRWorker handles errors."""
    worker = BSRWorker(
        ckpt_path=Path("/fake/model.ckpt"),
        yaml_path=Path("/fake/config.yaml"),
        output_path=Path("/fake/output.gguf"),
    )
    
    error_calls = []
    finished_calls = []
    worker.error.connect(lambda e: error_calls.append(e))
    worker.finished.connect(lambda p: finished_calls.append(p))
    
    # Mock convert to raise error
    with patch('converter.bsr.convert.convert') as mock_convert:
        mock_convert.side_effect = RuntimeError("Test error")
        
        worker.run()
    
    assert len(error_calls) == 1
    assert "Test error" in error_calls[0]
    assert len(finished_calls) == 0


def test_bsr_worker_captures_stdout():
    """Test BSRWorker captures and emits stdout as log messages."""
    worker = BSRWorker(
        ckpt_path=Path("/fake/model.ckpt"),
        yaml_path=Path("/fake/config.yaml"),
        output_path=Path("/fake/output.gguf"),
    )
    
    log_calls = []
    worker.log_message.connect(lambda m: log_calls.append(m))
    
    # Mock convert to print something
    def mock_convert_func(**kwargs):
        print("Loading checkpoint: /fake/model.ckpt")
        print("Writing metadata...")
    
    with patch('converter.bsr.convert.convert', side_effect=mock_convert_func):
        worker.run()
    
    # Verify log messages were captured
    assert "Loading checkpoint: /fake/model.ckpt" in log_calls
    assert "Writing metadata..." in log_calls
