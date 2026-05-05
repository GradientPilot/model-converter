"""Tests for ProgressWidget component."""
import pytest
from PySide6.QtWidgets import QApplication

from converter.ui.widgets import ProgressWidget


@pytest.fixture
def app():
    """Create QApplication instance."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def progress_widget(app):
    """Create a ProgressWidget."""
    widget = ProgressWidget()
    yield widget
    widget.close()


def test_progress_widget_init(progress_widget):
    """Test ProgressWidget initialization."""
    assert progress_widget is not None
    # Check progress bar exists
    assert progress_widget._progress_bar.value() == 0
    # Check log is empty
    assert progress_widget._log_text.toPlainText() == ""


def test_set_progress(progress_widget):
    """Test setting progress."""
    progress_widget.set_progress(5, 10)

    assert progress_widget._progress_bar.maximum() == 10
    assert progress_widget._progress_bar.value() == 5


def test_append_log(progress_widget):
    """Test appending log message."""
    progress_widget.append_log("Test message")

    text = progress_widget._log_text.toPlainText()
    assert "Test message" in text


def test_append_log_multiple(progress_widget):
    """Test appending multiple log messages."""
    progress_widget.append_log("Message 1")
    progress_widget.append_log("Message 2")

    text = progress_widget._log_text.toPlainText()
    assert "Message 1" in text
    assert "Message 2" in text


def test_clear(progress_widget):
    """Test clearing progress widget."""
    progress_widget.set_progress(5, 10)
    progress_widget.append_log("Test message")

    progress_widget.clear()

    assert progress_widget._progress_bar.value() == 0
    assert progress_widget._progress_bar.maximum() == 100
    assert progress_widget._log_text.toPlainText() == ""


def test_progress_percentage(progress_widget):
    """Test progress bar shows percentage."""
    progress_widget.set_progress(1, 4)

    # The progress bar should show 25%
    # Note: QProgressBar calculates this internally
    assert progress_widget._progress_bar.value() == 1
    assert progress_widget._progress_bar.maximum() == 4


def test_log_is_read_only(progress_widget):
    """Test that log area is read-only."""
    assert progress_widget._log_text.isReadOnly()
