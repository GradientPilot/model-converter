"""Tests for stylesheet definitions."""
import pytest
from converter.ui.styles import DARK_STYLESHEET


def test_stylesheet_is_string():
    """Test stylesheet is a non-empty string."""
    assert isinstance(DARK_STYLESHEET, str)
    assert len(DARK_STYLESHEET) > 0


def test_stylesheet_has_required_selectors():
    """Test stylesheet contains required selectors."""
    required_selectors = [
        "QWidget",
        "QMainWindow",
        "QPushButton",
        "QLabel",
        "QTextEdit",
        "QComboBox",
        "QProgressBar",
        "QTabWidget",
        "QTabBar",
    ]
    for selector in required_selectors:
        assert selector in DARK_STYLESHEET, f"Missing selector: {selector}"


def test_stylesheet_has_custom_object_names():
    """Test stylesheet contains custom object name styles."""
    custom_names = ["#DropZone", "#ConvertButton"]
    for name in custom_names:
        assert name in DARK_STYLESHEET, f"Missing custom style: {name}"


def test_stylesheet_has_dark_colors():
    """Test stylesheet uses dark theme colors."""
    # Dark backgrounds typically use values like #2E2E2E, #333333, etc.
    assert "#2E2E2E" in DARK_STYLESHEET or "#333333" in DARK_STYLESHEET
    # Light text color
    assert "#F0F0F0" in DARK_STYLESHEET or "#FFFFFF" in DARK_STYLESHEET
