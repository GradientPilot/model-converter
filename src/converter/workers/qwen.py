"""Qwen3-ASR model conversion worker."""
import os
import subprocess
import sys
from pathlib import Path
from typing import Literal

from converter.workers.base import BaseWorker
from converter.shared.config import LLAMA_QUANTIZE_PATH, QWEN_SCRIPTS_DIR, PROJECT_ROOT
from converter.shared.pipeline_config import load_pipeline
from converter.shared.types import QwenQuantizationType


# Backward compatibility - expose pipeline scripts at module level
ASR_SCRIPTS = [step.script for step in load_pipeline("qwen", "asr").steps]
ALIGNER_SCRIPTS = [step.script for step in load_pipeline("qwen", "aligner").steps]


class QwenWorker(BaseWorker):
    """
    Worker for converting Qwen3-ASR models.

    Runs in a separate QThread to avoid blocking the UI.
    Executes numbered export scripts in sequence.
    """

    def __init__(
        self,
        model_dir: Path,
        output_dir: Path,
        quantization: QwenQuantizationType = QwenQuantizationType.INT4,
        model_type: Literal["asr", "aligner", "both"] = "both",
    ):
        super().__init__(output_dir)
        self.model_dir = Path(model_dir)
        self.quantization = quantization
        self.model_type = model_type
    
    @property
    def output_dir(self) -> Path:
        """Backward compatibility alias for output_path."""
        return self.output_path

    def _run_script(self, script_name: str, env: dict) -> bool:
        """Run a single script and return success status."""
        # Check for cancellation
        if self.check_cancelled():
            return False

        script_path = QWEN_SCRIPTS_DIR / script_name

        self.emit_log(f"Running {script_name}...")

        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                cwd=str(self.output_path),
                env=env,
            )

            # Log stdout
            if result.stdout:
                for line in result.stdout.strip().split('\n'):
                    if line.strip():
                        self.emit_log(line)

            # Log stderr if there's an error
            if result.returncode != 0:
                if result.stderr:
                    for line in result.stderr.strip().split('\n'):
                        if line.strip():
                            self.emit_log(f"STDERR: {line}")
                self.error.emit(f"Script failed: {script_name}")
                return False

            return True

        except Exception as e:
            self.error.emit(f"Failed to run {script_name}: {e}")
            return False

    def run(self) -> None:
        """Execute the conversion pipeline."""
        try:
            # Determine which scripts to run using load_pipeline
            scripts = []
            if self.model_type in ("asr", "both"):
                pipeline = load_pipeline("qwen", "asr")
                scripts.extend([step.script for step in pipeline.steps])
            if self.model_type in ("aligner", "both"):
                pipeline = load_pipeline("qwen", "aligner")
                scripts.extend([step.script for step in pipeline.steps])

            total_scripts = len(scripts)

            # Prepare environment
            env = dict(os.environ)
            # PYTHONPATH must include PROJECT_ROOT so scripts can find vendor modules
            # and config from converter.qwen.config
            env["PYTHONPATH"] = str(PROJECT_ROOT)
            env["MODEL_PATH"] = str(self.model_dir)
            env["OUTPUT_DIR"] = str(self.output_path)
            env["QUANTIZATION"] = self.quantization.value
            env["LLAMA_QUANTIZE_PATH"] = str(LLAMA_QUANTIZE_PATH)
            # Fix Windows console encoding for Unicode output (torch.onnx uses ✅ etc.)
            env["PYTHONIOENCODING"] = "utf-8"

            # Create output directory
            self.output_path.mkdir(parents=True, exist_ok=True)

            # Run scripts
            for i, script in enumerate(scripts, 1):
                if not self._run_script(script, env):
                    return  # Error already emitted
                self.emit_progress(i, total_scripts)

            # Success
            self.finished.emit(str(self.output_path))

        except Exception as e:
            self.error.emit(f"Pipeline failed: {e}")
