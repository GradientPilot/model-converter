"""Tests for BSRoformer tab."""
import pytest
from pathlib import Path
from PySide6.QtWidgets import QApplication

from converter.ui.bsr_tab import BSRTab


@pytest.fixture
def app():
    """Create QApplication instance."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def bsr_tab(app):
    """Create a BSRTab widget."""
    widget = BSRTab()
    yield widget
    widget.close()


def test_bsr_tab_init(bsr_tab):
    """Test BSRTab initialization."""
    assert bsr_tab is not None
    # Check UI elements exist
    assert hasattr(bsr_tab, '_ckpt_zone')
    assert hasattr(bsr_tab, '_yaml_zone')
    assert hasattr(bsr_tab, '_quant_combo')
    assert hasattr(bsr_tab, '_progress')
    assert hasattr(bsr_tab, '_convert_btn')


def test_bsr_tab_has_quantization_options(bsr_tab):
    """Test that quantization combo has options."""
    combo = bsr_tab._quant_combo
    assert combo.count() > 0


def test_bsr_tab_set_ui_enabled(bsr_tab):
    """Test enabling/disabling UI."""
    # Disable UI
    bsr_tab.set_ui_enabled(False)
    assert not bsr_tab._convert_btn.isEnabled()
    assert not bsr_tab._quant_combo.isEnabled()
    assert not bsr_tab._ckpt_zone.isEnabled()
    assert not bsr_tab._yaml_zone.isEnabled()
    
    # Enable UI
    bsr_tab.set_ui_enabled(True)
    assert bsr_tab._convert_btn.isEnabled()
    assert bsr_tab._quant_combo.isEnabled()
    assert bsr_tab._ckpt_zone.isEnabled()
    assert bsr_tab._yaml_zone.isEnabled()


def test_bsr_tab_convert_button_object_name(bsr_tab):
    """Test convert button has correct objectName."""
    assert bsr_tab._convert_btn.objectName() == "ConvertButton"


def test_bsr_tab_file_drop_updates_state(bsr_tab, tmp_path):
    """Test file drop updates internal state."""
    # Create temporary files
    ckpt_path = tmp_path / "test.ckpt"
    ckpt_path.write_bytes(b"FAKE")
    yaml_path = tmp_path / "test.yaml"
    yaml_path.write_text("test: value")
    
    # Simulate drops
    bsr_tab._on_ckpt_dropped(str(ckpt_path))
    bsr_tab._on_yaml_dropped(str(yaml_path))
    
    # Check state was updated
    assert bsr_tab._ckpt_path == ckpt_path
    assert bsr_tab._yaml_path == yaml_path


def test_bsr_tab_quantization_combo_data(bsr_tab):
    """Test quantization combo has valid data items."""
    combo = bsr_tab._quant_combo
    
    # Check each item has data
    for i in range(combo.count()):
        data = combo.itemData(i)
        assert data is not None
        assert isinstance(data, str)
        assert len(data) > 0


def test_bsr_tab_progress_widget_initial_state(bsr_tab):
    """Test progress widget starts empty."""
    progress = bsr_tab._progress
    
    # Progress should start at 0
    assert progress._progress_bar.value() == 0
    # Log should be empty
    assert progress._log_text.toPlainText() == ""
