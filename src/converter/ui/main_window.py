"""Main Window for Model Converter GUI Application."""
from typing import Optional

from PySide6.QtWidgets import QMainWindow, QTabWidget, QWidget

from converter.ui.bsr_tab import BSRTab
from converter.ui.qwen_tab import QwenTab
from converter.ui.styles import DARK_STYLESHEET


class MainWindow(QMainWindow):
    """Main application window with tabs for different model converters."""

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Setup the UI components."""
        # Window settings
        self.setWindowTitle("模型转换器")
        self.resize(800, 600)

        # Apply dark theme
        self.setStyleSheet(DARK_STYLESHEET)

        # Create tab widget
        self._tab_widget = QTabWidget()
        self.setCentralWidget(self._tab_widget)

        # Add tabs
        self._bsr_tab = BSRTab()
        self._tab_widget.addTab(self._bsr_tab, "BSRoformer")

        self._qwen_tab = QwenTab()
        self._tab_widget.addTab(self._qwen_tab, "Qwen3-ASR")

    def set_ui_enabled(self, enabled: bool) -> None:
        """Enable or disable all tabs."""
        self._bsr_tab.set_ui_enabled(enabled)
        self._qwen_tab.set_ui_enabled(enabled)
        self._tab_widget.setEnabled(enabled)


def main() -> int:
    """Application entry point."""
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    # Apply application-wide stylesheet
    app.setStyleSheet(DARK_STYLESHEET)

    # Create and show main window
    window = MainWindow()
    window.show()

    return app.exec()
