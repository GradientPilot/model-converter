"""Tests for DropZone widget."""
import pytest
from pathlib import Path
from PySide6.QtCore import QMimeData, QUrl, Qt
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import QApplication

from converter.ui.widgets import DropZone


@pytest.fixture
def dropzone(qtbot):
    """Create a DropZone widget."""
    widget = DropZone()
    qtbot.addWidget(widget)
    return widget


def test_dropzone_init(dropzone):
    """Test DropZone initialization."""
    assert dropzone.objectName() == "DropZone"
    assert dropzone.acceptDrops()
    assert dropzone.text() == "拖放文件到此处"


def test_dropzone_set_file_filter(dropzone):
    """Test setting file filter."""
    dropzone.set_file_filter("*.ckpt")
    # No direct way to check, but should not raise


def test_dropzone_set_mode(dropzone):
    """Test setting mode."""
    dropzone.set_mode("folder")
    assert "文件夹" in dropzone.text()


def test_dropzone_accepts_file_drop(dropzone, tmp_path, qtbot):
    """Test DropZone accepts valid file drop."""
    # Create a test file
    test_file = tmp_path / "test.ckpt"
    test_file.write_text("test")
    
    dropzone.set_file_filter("*.ckpt")
    dropzone.set_mode("file")
    
    # Track signal
    with qtbot.waitSignal(dropzone.file_dropped, timeout=1000) as blocker:
        # Simulate drop
        mime_data = QMimeData()
        mime_data.setUrls([QUrl.fromLocalFile(str(test_file))])
        drop_event = QDropEvent(
            dropzone.rect().center(),
            Qt.DropAction.CopyAction,
            mime_data,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier
        )
        dropzone.dropEvent(drop_event)
    
    assert blocker.args[0] == str(test_file)


def test_dropzone_accepts_folder_drop(dropzone, tmp_path, qtbot):
    """Test DropZone accepts valid folder drop."""
    test_folder = tmp_path / "model_dir"
    test_folder.mkdir()
    
    dropzone.set_mode("folder")
    
    # Track signal
    with qtbot.waitSignal(dropzone.file_dropped, timeout=1000) as blocker:
        mime_data = QMimeData()
        mime_data.setUrls([QUrl.fromLocalFile(str(test_folder))])
        drop_event = QDropEvent(
            dropzone.rect().center(),
            Qt.DropAction.CopyAction,
            mime_data,
            Qt.MouseButton.LeftButton,
            Qt.KeyboardModifier.NoModifier
        )
        dropzone.dropEvent(drop_event)
    
    assert blocker.args[0] == str(test_folder)


def test_dropzone_rejects_wrong_extension(dropzone, tmp_path):
    """Test DropZone rejects file with wrong extension."""
    test_file = tmp_path / "test.txt"
    test_file.write_text("test")
    
    dropzone.set_file_filter("*.ckpt")
    dropzone.set_mode("file")
    
    mime_data = QMimeData()
    mime_data.setUrls([QUrl.fromLocalFile(str(test_file))])
    drag_event = QDragEnterEvent(
        dropzone.rect().center(),
        Qt.DropAction.CopyAction,
        mime_data,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier
    )
    
    dropzone.dragEnterEvent(drag_event)
    # Event should be ignored (not accepted)
    assert not drag_event.isAccepted()
