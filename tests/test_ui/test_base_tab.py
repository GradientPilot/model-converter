"""Tests for BaseConversionTab."""
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch
from PySide6.QtCore import QThread
from PySide6.QtWidgets import QApplication, QPushButton

from converter.ui.base_tab import BaseConversionTab
from converter.workers.base import BaseWorker


# Concrete implementation for testing
class TestConversionTab(BaseConversionTab):
    """Test implementation of BaseConversionTab."""
    
    def __init__(self, parent=None):
        self._test_worker_class = None
        self._test_validation_result = (True, "")
        super().__init__(parent)
    
    def _setup_ui(self) -> None:
        """Setup test UI."""
        from PySide6.QtWidgets import QVBoxLayout, QLabel
        layout = QVBoxLayout(self)
        
        # Add some test widgets
        self._test_label = QLabel("Test Tab")
        self._test_button = QPushButton("Test Button")
        self._convert_btn = QPushButton("Convert")
        self._progress = MagicMock()
        
        layout.addWidget(self._test_label)
        layout.addWidget(self._test_button)
        layout.addWidget(self._convert_btn)
    
    def _connect_signals(self) -> None:
        """Connect test signals."""
        self._test_button.clicked.connect(self._on_test_clicked)
    
    def _create_worker(self) -> BaseWorker:
        """Create test worker."""
        worker = MagicMock(spec=BaseWorker)
        worker.output_path = Path("test_output.gguf")
        return worker
    
    def validate_inputs(self) -> tuple[bool, str]:
        """Return test validation result."""
        return self._test_validation_result
    
    def set_ui_enabled(self, enabled: bool) -> None:
        """Enable/disable test UI."""
        self._test_button.setEnabled(enabled)
        self._convert_btn.setEnabled(enabled)
    
    def _on_test_clicked(self) -> None:
        """Test button clicked handler."""
        pass


@pytest.fixture
def app():
    """Create QApplication instance."""
    app_instance = QApplication.instance()
    if app_instance is None:
        app_instance = QApplication([])
    yield app_instance


class TestBaseConversionTabAbstract:
    """Tests for abstract base class behavior."""
    
    def test_cannot_instantiate_base_class(self):
        """Test that BaseConversionTab cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseConversionTab()
    
    def test_concrete_implementation_can_be_instantiated(self, app):
        """Test that concrete implementation can be created."""
        tab = TestConversionTab()
        assert tab is not None
        tab.close()
    
    def test_concrete_implementation_has_required_attributes(self, app):
        """Test that concrete implementation has required attributes."""
        tab = TestConversionTab()
        assert hasattr(tab, '_worker')
        assert hasattr(tab, '_thread')
        assert hasattr(tab, '_progress')
        assert hasattr(tab, '_convert_btn')
        tab.close()


class TestBaseConversionTabMethods:
    """Tests for public methods."""
    
    def test_cancel_conversion_calls_worker_cancel(self, app):
        """Test cancel_conversion calls worker.cancel()."""
        tab = TestConversionTab()
        tab._worker = MagicMock()
        tab._worker.cancel = MagicMock()
        
        tab.cancel_conversion()
        
        tab._worker.cancel.assert_called_once()
        tab.close()
    
    def test_cancel_conversion_no_worker(self, app):
        """Test cancel_conversion works when no worker exists."""
        tab = TestConversionTab()
        tab._worker = None
        
        # Should not raise
        tab.cancel_conversion()
        tab.close()
    
    def test_cleanup_thread_quits_and_waits(self, app):
        """Test _cleanup_thread properly cleans up thread."""
        tab = TestConversionTab()
        
        # Create mock thread
        mock_thread = MagicMock(spec=QThread)
        tab._thread = mock_thread
        tab._worker = MagicMock()
        
        tab._cleanup_thread()
        
        mock_thread.quit.assert_called_once()
        mock_thread.wait.assert_called_once()
        assert tab._thread is None
        assert tab._worker is None
        tab.close()
    
    def test_cleanup_thread_no_thread(self, app):
        """Test _cleanup_thread works when no thread exists."""
        tab = TestConversionTab()
        tab._thread = None
        tab._worker = None
        
        # Should not raise
        tab._cleanup_thread()
        
        assert tab._thread is None
        assert tab._worker is None
        tab.close()


class TestBaseConversionTabValidation:
    """Tests for validation in start_conversion."""
    
    @patch('converter.ui.base_tab.QMessageBox')
    def test_start_conversion_fails_validation(self, mock_msgbox, app):
        """Test start_conversion shows warning when validation fails."""
        tab = TestConversionTab()
        tab._test_validation_result = (False, "Test error message")
        
        tab.start_conversion()
        
        mock_msgbox.warning.assert_called_once()
        # Should not create worker/thread
        assert tab._worker is None
        assert tab._thread is None
        tab.close()
    
    @patch('converter.ui.base_tab.QMessageBox')
    def test_start_conversion_passes_validation(self, mock_msgbox, app):
        """Test start_conversion proceeds when validation passes."""
        tab = TestConversionTab()
        tab._test_validation_result = (True, "")
        
        # Mock QThread to avoid actual threading
        with patch('converter.ui.base_tab.QThread') as mock_qthread:
            mock_thread_instance = MagicMock()
            mock_qthread.return_value = mock_thread_instance
            
            tab.start_conversion()
            
            # Warning should not be shown
            mock_msgbox.warning.assert_not_called()
            
            # Worker and thread should be created
            assert tab._worker is not None
            assert tab._thread is not None
            
            # Thread should be started
            mock_thread_instance.start.assert_called_once()
        tab.close()


class TestBaseConversionTabSignals:
    """Tests for signal handlers."""
    
    @patch('converter.ui.base_tab.QMessageBox')
    def test_on_finished_calls_cleanup_and_shows_message(self, mock_msgbox, app):
        """Test _on_finished properly handles completion."""
        tab = TestConversionTab()
        tab._worker = MagicMock()
        tab._thread = MagicMock()
        
        with patch.object(tab, '_cleanup_thread'), \
             patch.object(tab, 'set_ui_enabled'):
            tab._on_finished("output.gguf")
            
            mock_msgbox.information.assert_called_once()
        
        tab.close()
    
    @patch('converter.ui.base_tab.QMessageBox')
    def test_on_error_calls_cleanup_and_shows_error(self, mock_msgbox, app):
        """Test _on_error properly handles errors."""
        tab = TestConversionTab()
        tab._worker = MagicMock()
        tab._thread = MagicMock()
        
        with patch.object(tab, '_cleanup_thread'), \
             patch.object(tab, 'set_ui_enabled'):
            tab._on_error("Test error")
            
            mock_msgbox.critical.assert_called_once()
        
        tab.close()
    
    @patch('converter.ui.base_tab.QMessageBox')
    def test_on_cancelled_calls_cleanup_and_shows_message(self, mock_msgbox, app):
        """Test _on_cancelled properly handles cancellation."""
        tab = TestConversionTab()
        tab._worker = MagicMock()
        tab._thread = MagicMock()
        
        with patch.object(tab, '_cleanup_thread'), \
             patch.object(tab, 'set_ui_enabled'):
            tab._on_cancelled()
            
            mock_msgbox.information.assert_called_once()
        
        tab.close()
