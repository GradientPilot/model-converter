"""Qwen3-ASR conversion tab."""
from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QLabel

from converter.ui.base_tab import BaseConversionTab
from converter.ui.widgets import DropZone, ProgressWidget
from converter.workers.qwen import QwenWorker
from converter.shared.validators import validate_qwen_model_dir
from converter.shared.types import QwenQuantizationType
from converter.shared.config import QWEN_QUANTIZATION_OPTIONS, LLAMA_QUANTIZE_PATH


class QwenTab(BaseConversionTab):
    """Qwen3-ASR 模型转换 Tab"""

    def __init__(self, parent: Optional[QWidget] = None):
        # Initialize state before calling super().__init__
        # because _setup_ui is called in base class __init__
        self._model_dir: Optional[Path] = None
        
        super().__init__(parent)

    def _setup_ui(self) -> None:
        """Setup the UI components."""
        layout = QVBoxLayout(self)

        # Top: Drop zone for model directory
        self._model_zone = DropZone()
        self._model_zone.set_mode("folder")
        self._model_zone.set_placeholder("拖放 Qwen 模型目录到此处")
        layout.addWidget(self._model_zone)

        # Middle: Quantization selector
        quant_layout = QHBoxLayout()
        quant_layout.addWidget(QLabel("量化方式:"))

        self._quant_combo = QComboBox()
        for label, value in QWEN_QUANTIZATION_OPTIONS:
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
        self._model_zone.file_dropped.connect(self._on_model_dropped)
        self._convert_btn.clicked.connect(self.start_conversion)
        self._cancel_btn.clicked.connect(self.cancel_conversion)

    def _create_worker(self) -> QwenWorker:
        """Create Qwen worker."""
        output_dir = self._model_dir
        quant_value = self._quant_combo.currentData()
        quantization = QwenQuantizationType(quant_value)
        
        return QwenWorker(
            model_dir=self._model_dir,
            output_dir=output_dir,
            quantization=quantization,
            model_type="both",
        )

    def validate_inputs(self) -> tuple[bool, str]:
        """Validate user inputs."""
        if not self._model_dir:
            return False, "请拖放 Qwen 模型目录"

        dir_result = validate_qwen_model_dir(self._model_dir)
        if not dir_result.is_valid:
            return False, dir_result.message

        if not LLAMA_QUANTIZE_PATH.exists():
            return False, f"llama-quantize.exe 未找到:\n{LLAMA_QUANTIZE_PATH}"

        return True, ""

    def set_ui_enabled(self, enabled: bool) -> None:
        """Enable or disable UI elements."""
        self._model_zone.setEnabled(enabled)
        self._quant_combo.setEnabled(enabled)
        self._convert_btn.setEnabled(enabled)
        self._cancel_btn.setEnabled(not enabled)

    def _on_model_dropped(self, path: str) -> None:
        """Handle model directory drop."""
        self._model_dir = Path(path)
