"""BSRoformer conversion tab."""
from pathlib import Path
from typing import Optional, Tuple

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QLabel, QMessageBox
)

from converter.ui.base_tab import BaseConversionTab
from converter.ui.widgets import DropZone, ProgressWidget
from converter.workers.bsr import BSRWorker
from converter.shared.validators import validate_ckpt_file, validate_yaml_file
from converter.shared.types import BSRQuantizationType
from converter.shared.config import BSR_QUANTIZATION_OPTIONS


class BSRTab(BaseConversionTab):
    """Tab for converting BSRoformer models to GGUF format."""

    def __init__(self, parent: Optional[QWidget] = None):
        # State
        self._ckpt_path: Optional[Path] = None
        self._yaml_path: Optional[Path] = None

        super().__init__(parent)

    def _setup_ui(self) -> None:
        """Setup the UI components."""
        layout = QVBoxLayout(self)

        # Top: Drop zones for .ckpt and .yaml
        drop_layout = QHBoxLayout()

        # CKPT drop zone
        self._ckpt_zone = DropZone()
        self._ckpt_zone.set_file_filter("*.ckpt")
        self._ckpt_zone.set_mode("file")
        self._ckpt_zone.set_placeholder("拖放 .ckpt 文件到此处")
        drop_layout.addWidget(self._ckpt_zone)

        # YAML drop zone
        self._yaml_zone = DropZone()
        self._yaml_zone.set_file_filter("*.yaml")
        self._yaml_zone.set_mode("file")
        self._yaml_zone.set_placeholder("拖放 .yaml 配置文件到此处")
        drop_layout.addWidget(self._yaml_zone)

        layout.addLayout(drop_layout)

        # Middle: Quantization selector
        quant_layout = QHBoxLayout()
        quant_layout.addWidget(QLabel("量化方式:"))

        self._quant_combo = QComboBox()
        for label, value in BSR_QUANTIZATION_OPTIONS:
            self._quant_combo.addItem(label, value)
        quant_layout.addWidget(self._quant_combo)
        quant_layout.addStretch()

        layout.addLayout(quant_layout)

        # Middle: Progress widget
        self._progress = ProgressWidget()
        layout.addWidget(self._progress)

        # Bottom: Convert and Cancel buttons
        btn_layout = QHBoxLayout()

        self._convert_btn = QPushButton("转换")
        self._convert_btn.setObjectName("ConvertButton")
        btn_layout.addWidget(self._convert_btn)

        self._cancel_btn = QPushButton("取消")
        self._cancel_btn.setObjectName("CancelButton")
        self._cancel_btn.setEnabled(False)
        btn_layout.addWidget(self._cancel_btn)

        layout.addLayout(btn_layout)

    def _connect_signals(self) -> None:
        """Connect signals to slots."""
        self._ckpt_zone.file_dropped.connect(self._on_ckpt_dropped)
        self._yaml_zone.file_dropped.connect(self._on_yaml_dropped)
        self._convert_btn.clicked.connect(self.start_conversion)
        self._cancel_btn.clicked.connect(self.cancel_conversion)

    def _on_ckpt_dropped(self, path: str) -> None:
        """Handle .ckpt file drop."""
        self._ckpt_path = Path(path)

    def _on_yaml_dropped(self, path: str) -> None:
        """Handle .yaml file drop."""
        self._yaml_path = Path(path)

    def start_conversion(self) -> None:
        """Override to add overwrite check."""
        # Check for existing output before proceeding
        output_path = self._ckpt_path.with_suffix(".gguf")
        if output_path.exists():
            reply = QMessageBox.question(
                self,
                "覆盖确认",
                f"Output file already exists:\n{output_path}\n\nOverwrite?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return

        super().start_conversion()

    def validate_inputs(self) -> Tuple[bool, str]:
        """Validate inputs before conversion."""
        if not self._ckpt_path:
            return False, "请拖放 .ckpt 文件"

        if not self._yaml_path:
            return False, "请拖放 .yaml 配置文件"

        ckpt_result = validate_ckpt_file(self._ckpt_path)
        if not ckpt_result.is_valid:
            return False, ckpt_result.message

        yaml_result = validate_yaml_file(self._yaml_path)
        if not yaml_result.is_valid:
            return False, yaml_result.message

        return True, ""

    def _create_worker(self) -> BSRWorker:
        """Create BSRWorker instance."""
        output_path = self._ckpt_path.with_suffix(".gguf")
        quant_value = self._quant_combo.currentData()
        quantization = BSRQuantizationType(quant_value)

        return BSRWorker(
            ckpt_path=self._ckpt_path,
            yaml_path=self._yaml_path,
            output_path=output_path,
            quantization=quantization,
        )

    def set_ui_enabled(self, enabled: bool) -> None:
        """Enable or disable UI elements."""
        self._ckpt_zone.setEnabled(enabled)
        self._yaml_zone.setEnabled(enabled)
        self._quant_combo.setEnabled(enabled)
        self._convert_btn.setEnabled(enabled)
        self._cancel_btn.setEnabled(not enabled)
