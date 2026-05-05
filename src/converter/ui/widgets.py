"""UI widgets for model converter."""
from pathlib import Path
from typing import Literal, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QProgressBar, QTextEdit, QLabel
)
from PySide6.QtGui import QDragEnterEvent, QDropEvent


class ProgressWidget(QWidget):
    """
    A widget showing conversion progress with a progress bar and log area.

    Methods:
        set_progress: Update progress bar (current, total)
        append_log: Add message to log area
        clear: Reset progress and clear log
    """

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup the UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Progress bar
        self._progress_bar = QProgressBar()
        self._progress_bar.setTextVisible(True)
        self._progress_bar.setFormat("%p% (%v/%m)")
        self._progress_bar.setValue(0)
        self._progress_bar.setMaximum(100)
        layout.addWidget(self._progress_bar)

        # Log area
        self._log_text = QTextEdit()
        self._log_text.setReadOnly(True)
        self._log_text.setMaximumHeight(150)
        self._log_text.setPlaceholderText("转换日志将在此处显示...")
        layout.addWidget(self._log_text)

    def set_progress(self, current: int, total: int) -> None:
        """Update progress bar.

        Args:
            current: Current progress value
            total: Total value (maximum)
        """
        self._progress_bar.setMaximum(total)
        self._progress_bar.setValue(current)

    def append_log(self, message: str) -> None:
        """Append message to log area.

        Args:
            message: Log message to append
        """
        self._log_text.append(message)
        # Auto-scroll to bottom
        cursor = self._log_text.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self._log_text.setTextCursor(cursor)

    def clear(self) -> None:
        """Reset progress and clear log."""
        self._progress_bar.setValue(0)
        self._progress_bar.setMaximum(100)
        self._log_text.clear()


class DropZone(QLabel):
    """
    A widget that accepts file/folder drops.
    
    Signals:
        file_dropped: Emitted when a valid file/folder is dropped
        
    Methods:
        set_file_filter: Set allowed file extensions (e.g., "*.ckpt")
        set_mode: Set "file" or "folder" mode
        set_placeholder: Set placeholder text
    """
    
    file_dropped = Signal(str)  # file_path
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self._file_filter: Optional[str] = None
        self._mode: Literal["file", "folder"] = "file"
        self._placeholder = "拖放文件到此处"
        self._is_drag_over = False
        
        # Setup widget
        self.setObjectName("DropZone")
        self.setAcceptDrops(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText(self._placeholder)
        self.setMinimumHeight(80)
    
    def set_file_filter(self, filter_pattern: str) -> None:
        """Set file extension filter (e.g., '*.ckpt' or '*.yaml')."""
        self._file_filter = filter_pattern
    
    def set_mode(self, mode: Literal["file", "folder"]) -> None:
        """Set drop mode to accept files or folders."""
        self._mode = mode
        if mode == "folder":
            self._placeholder = "拖放文件夹到此处"
        else:
            self._placeholder = "拖放文件到此处"
        self.setText(self._placeholder)
    
    def set_placeholder(self, text: str) -> None:
        """Set placeholder text."""
        self._placeholder = text
        if not self._is_drag_over:
            self.setText(text)
    
    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        """Handle drag enter event."""
        if not event.mimeData().hasUrls():
            event.ignore()
            return
        
        # Get the first URL
        url = event.mimeData().urls()[0]
        path = Path(url.toLocalFile())
        
        # Check if valid for mode
        if self._mode == "folder" and path.is_dir():
            event.acceptProposedAction()
            self._set_drag_style(True)
        elif self._mode == "file" and path.is_file():
            # Check file filter if set
            if self._file_filter:
                if path.match(self._file_filter):
                    event.acceptProposedAction()
                    self._set_drag_style(True)
                else:
                    event.ignore()
            else:
                event.acceptProposedAction()
                self._set_drag_style(True)
        else:
            event.ignore()
    
    def dragLeaveEvent(self, event) -> None:
        """Handle drag leave event."""
        self._set_drag_style(False)
    
    def dropEvent(self, event: QDropEvent) -> None:
        """Handle drop event."""
        self._set_drag_style(False)
        
        urls = event.mimeData().urls()
        if urls:
            path = Path(urls[0].toLocalFile())
            self.setText(str(path.name))
            self.file_dropped.emit(str(path))
    
    def _set_drag_style(self, active: bool) -> None:
        """Set visual feedback for drag state."""
        self._is_drag_over = active
        if active:
            self.setStyleSheet("QLabel#DropZone { border-color: #0078D7; background-color: #3A3A3A; }")
        else:
            self.setStyleSheet("")  # Reset to stylesheet default
