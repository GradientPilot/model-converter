"""Tests for MainWindow."""
import pytest
from PySide6.QtWidgets import QApplication, QTabWidget

from converter.ui.main_window import MainWindow


@pytest.fixture
def main_window(qtbot):
    """Create a MainWindow widget."""
    window = MainWindow()
    qtbot.addWidget(window)
    return window


def test_main_window_init(main_window):
    """Test MainWindow initialization."""
    assert main_window is not None
    assert main_window.windowTitle() == "模型转换器"


def test_main_window_has_tabs(main_window):
    """Test MainWindow has tab widget."""
    tab_widget = main_window.findChild(QTabWidget)
    assert tab_widget is not None


def test_main_window_has_two_tabs(main_window):
    """Test MainWindow has exactly two tabs."""
    assert main_window._tab_widget.count() == 2


def test_main_window_tab_names(main_window):
    """Test tab names are correct."""
    assert main_window._tab_widget.tabText(0) == "BSRoformer"
    assert main_window._tab_widget.tabText(1) == "Qwen3-ASR"


def test_main_window_has_bsr_tab(main_window):
    """Test MainWindow has BSR tab."""
    assert hasattr(main_window, '_bsr_tab')
    assert main_window._bsr_tab is not None


def test_main_window_has_qwen_tab(main_window):
    """Test MainWindow has Qwen tab."""
    assert hasattr(main_window, '_qwen_tab')
    assert main_window._qwen_tab is not None


def test_main_window_set_ui_enabled(main_window):
    """Test set_ui_enabled disables tabs."""
    main_window.set_ui_enabled(False)
    assert not main_window._tab_widget.isEnabled()

    main_window.set_ui_enabled(True)
    assert main_window._tab_widget.isEnabled()


def test_main_window_size(main_window):
    """Test window size."""
    assert main_window.width() == 800
    assert main_window.height() == 600
