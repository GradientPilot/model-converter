"""Tests for BaseWorker abstract class."""
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from PySide6.QtCore import QCoreApplication, Signal

from converter.workers.base import BaseWorker
from converter.shared.errors import ConversionError, ErrorType


class ConcreteWorker(BaseWorker):
    """Concrete worker implementation for testing."""
    
    def __init__(self, output_path: Path):
        super().__init__(output_path)
        self.run_called = False
    
    def run(self) -> None:
        """Execute the conversion."""
        self.run_called = True
        # Emit finish with output path
        self.finished.emit(str(self.output_path))


@pytest.fixture
def temp_output_path(tmp_path: Path) -> Path:
    """Create a temporary output path."""
    output_path = tmp_path / "output.gguf"
    return output_path


@pytest.fixture
def concrete_worker(temp_output_path: Path) -> ConcreteWorker:
    """Create a concrete worker for testing."""
    return ConcreteWorker(temp_output_path)


@pytest.fixture
def qapp():
    """Create QCoreApplication instance for Qt signal testing."""
    app = QCoreApplication.instance()
    if app is None:
        app = QCoreApplication([])
    yield app


class TestBaseWorkerAbstract:
    """Test that BaseWorker is abstract and cannot be instantiated directly."""
    
    def test_base_worker_is_abc(self):
        """BaseWorker should be an abstract class."""
        with pytest.raises(TypeError):
            BaseWorker(Path("output.gguf"))
    
    def test_concrete_worker_can_be_instantiated(self, temp_output_path: Path):
        """Concrete worker subclass can be instantiated."""
        worker = ConcreteWorker(temp_output_path)
        assert worker.output_path == temp_output_path
        assert worker._is_cancelled is False


class TestCancellation:
    """Test cancellation functionality."""
    
    def test_cancel_sets_flag(self, concrete_worker: ConcreteWorker):
        """cancel() should set _is_cancelled to True."""
        assert concrete_worker._is_cancelled is False
        concrete_worker.cancel()
        assert concrete_worker._is_cancelled is True
    
    def test_check_cancelled_returns_false_when_not_cancelled(
        self, concrete_worker: ConcreteWorker
    ):
        """check_cancelled() should return False when not cancelled."""
        assert concrete_worker.check_cancelled() is False
    
    def test_check_cancelled_returns_true_when_cancelled(
        self, concrete_worker: ConcreteWorker
    ):
        """check_cancelled() should return True when cancelled."""
        concrete_worker.cancel()
        assert concrete_worker.check_cancelled() is True
    
    def test_cancelled_signal_exists(self, concrete_worker: ConcreteWorker):
        """cancelled signal should exist."""
        assert hasattr(concrete_worker, 'cancelled')
        assert isinstance(concrete_worker.cancelled, Signal)


class TestSignals:
    """Test signal definitions."""
    
    def test_finished_signal_exists(self, concrete_worker: ConcreteWorker):
        """finished signal should exist."""
        assert hasattr(concrete_worker, 'finished')
        assert isinstance(concrete_worker.finished, Signal)
    
    def test_error_signal_exists(self, concrete_worker: ConcreteWorker):
        """error signal should exist."""
        assert hasattr(concrete_worker, 'error')
        assert isinstance(concrete_worker.error, Signal)
    
    def test_log_message_signal_exists(self, concrete_worker: ConcreteWorker):
        """log_message signal should exist."""
        assert hasattr(concrete_worker, 'log_message')
        assert isinstance(concrete_worker.log_message, Signal)
    
    def test_progress_updated_signal_exists(self, concrete_worker: ConcreteWorker):
        """progress_updated signal should exist."""
        assert hasattr(concrete_worker, 'progress_updated')
        assert isinstance(concrete_worker.progress_updated, Signal)


class TestHelperMethods:
    """Test helper methods."""
    
    def test_emit_log_method_exists(self, concrete_worker: ConcreteWorker):
        """emit_log method should exist."""
        assert hasattr(concrete_worker, 'emit_log')
        assert callable(concrete_worker.emit_log)
    
    def test_emit_progress_method_exists(self, concrete_worker: ConcreteWorker):
        """emit_progress method should exist."""
        assert hasattr(concrete_worker, 'emit_progress')
        assert callable(concrete_worker.emit_progress)
    
    def test_emit_error_method_exists(self, concrete_worker: ConcreteWorker):
        """emit_error method should exist."""
        assert hasattr(concrete_worker, 'emit_error')
        assert callable(concrete_worker.emit_error)


class TestConcreteWorker:
    """Test concrete worker implementation."""
    
    def test_run_method_calls_finished(
        self, concrete_worker: ConcreteWorker, qapp
    ):
        """run() should set run_called to True."""
        concrete_worker.run()
        assert concrete_worker.run_called is True
    
    def test_output_path_is_set(self, temp_output_path: Path):
        """output_path should be set correctly."""
        worker = ConcreteWorker(temp_output_path)
        assert worker.output_path == temp_output_path
