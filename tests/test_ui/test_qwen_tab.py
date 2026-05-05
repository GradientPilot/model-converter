"""Tests for Qwen3-ASR tab."""
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from PySide6.QtWidgets import QApplication

from converter.ui.qwen_tab import QwenTab


@pytest.fixture
def qwen_tab(qtbot):
    """Create a QwenTab widget."""
    widget = QwenTab()
    qtbot.addWidget(widget)
    return widget


def test_qwen_tab_init(qwen_tab):
    """Test QwenTab initialization."""
    assert qwen_tab is not None
    # Check UI elements exist
    assert hasattr(qwen_tab, '_model_zone')
    assert hasattr(qwen_tab, '_quant_combo')
    assert hasattr(qwen_tab, '_progress')
    assert hasattr(qwen_tab, '_convert_btn')


def test_qwen_tab_has_quantization_options(qwen_tab):
    """Test that quantization combo has options."""
    combo = qwen_tab._quant_combo
    assert combo.count() > 0


def test_qwen_tab_set_ui_enabled(qwen_tab):
    """Test enabling/disabling UI."""
    qwen_tab.set_ui_enabled(False)
    assert not qwen_tab._convert_btn.isEnabled()

    qwen_tab.set_ui_enabled(True)
    assert qwen_tab._convert_btn.isEnabled()


def test_qwen_tab_convert_button_object_name(qwen_tab):
    """Test convert button has correct objectName."""
    assert qwen_tab._convert_btn.objectName() == "ConvertButton"


def test_qwen_tab_model_zone_is_folder_mode(qwen_tab):
    """Test model zone is in folder mode."""
    assert qwen_tab._model_zone._mode == "folder"


def test_qwen_tab_on_model_dropped(qwen_tab, tmp_path):
    """Test model directory drop sets path."""
    model_dir = tmp_path / "model"
    model_dir.mkdir()

    qwen_tab._on_model_dropped(str(model_dir))

    assert qwen_tab._model_dir == model_dir


def test_qwen_tab_on_convert_clicked_no_model(qwen_tab, qtbot):
    """Test convert shows error when no model directory."""
    qwen_tab._model_dir = None

    # Mock _create_worker to verify it's not called
    with patch.object(qwen_tab, '_create_worker') as mock_create:
        qwen_tab.start_conversion()
        mock_create.assert_not_called()


def test_qwen_tab_on_convert_clicked_invalid_model(qwen_tab, tmp_path, qtbot):
    """Test convert shows error for invalid model directory."""
    # Create empty directory (no config.json)
    invalid_dir = tmp_path / "invalid_model"
    invalid_dir.mkdir()

    qwen_tab._model_dir = invalid_dir

    # Mock _create_worker to verify it's not called
    with patch.object(qwen_tab, '_create_worker') as mock_create:
        qwen_tab.start_conversion()
        mock_create.assert_not_called()


def test_qwen_tab_quantization_default(qwen_tab):
    """Test default quantization value."""
    # First item should be FP32 based on QWEN_QUANTIZATION_OPTIONS
    assert qwen_tab._quant_combo.currentData() == "fp32"


def test_qwen_tab_quantization_options_count(qwen_tab):
    """Test quantization combo has correct number of options."""
    # Should match QWEN_QUANTIZATION_OPTIONS length (4 options)
    assert qwen_tab._quant_combo.count() == 4


def test_qwen_tab_quantization_values(qwen_tab):
    """Test quantization combo has correct values."""
    expected_values = ["fp32", "fp16", "int8", "int4"]
    for i, expected in enumerate(expected_values):
        assert qwen_tab._quant_combo.itemData(i) == expected


def test_qwen_tab_set_ui_enables_all_controls(qwen_tab):
    """Test set_ui_enabled affects all controls."""
    qwen_tab.set_ui_enabled(False)
    assert not qwen_tab._model_zone.isEnabled()
    assert not qwen_tab._quant_combo.isEnabled()
    assert not qwen_tab._convert_btn.isEnabled()

    qwen_tab.set_ui_enabled(True)
    assert qwen_tab._model_zone.isEnabled()
    assert qwen_tab._quant_combo.isEnabled()
    assert qwen_tab._convert_btn.isEnabled()


def test_qwen_tab_progress_widget_exists(qwen_tab):
    """Test progress widget is initialized."""
    assert qwen_tab._progress is not None
    assert hasattr(qwen_tab._progress, 'set_progress')
    assert hasattr(qwen_tab._progress, 'append_log')
    assert hasattr(qwen_tab._progress, 'clear')


def test_qwen_tab_model_zone_placeholder(qwen_tab):
    """Test model zone has correct placeholder."""
    assert "Qwen 模型目录" in qwen_tab._model_zone._placeholder


def test_qwen_tab_convert_button_text(qwen_tab):
    """Test convert button has correct text."""
    assert "转换" in qwen_tab._convert_btn.text()
