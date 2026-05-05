"""BSRoformer model conversion worker."""
import io
import sys
from pathlib import Path

from converter.workers.base import BaseWorker
from converter.shared.types import BSRQuantizationType


class BSRWorker(BaseWorker):
    """
    Worker for converting BSRoformer models to GGUF format.
    
    Runs in a separate QThread to avoid blocking the UI.
    """

    def __init__(
        self,
        ckpt_path: Path,
        yaml_path: Path,
        output_path: Path,
        quantization: BSRQuantizationType = BSRQuantizationType.FP32,
    ):
        super().__init__(output_path)
        self.ckpt_path = Path(ckpt_path)
        self.yaml_path = Path(yaml_path)
        self.quantization = quantization
    
    def run(self) -> None:
        """Execute the conversion."""
        try:
            # Check for cancellation
            if self.check_cancelled():
                return

            # Import here to avoid circular imports and heavy deps at module load
            from converter.bsr.convert import convert

            # Capture stdout
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()

            try:
                # Call conversion
                convert(
                    ckpt_path=str(self.ckpt_path),
                    output_path=str(self.output_path),
                    config_path=str(self.yaml_path),
                    dtype=self.quantization.value,
                )

                # Get captured output
                log_output = sys.stdout.getvalue()
                for line in log_output.split('\n'):
                    if line.strip():
                        self.emit_log(line)

            finally:
                sys.stdout = old_stdout

            # Check for cancellation after conversion
            if self.check_cancelled():
                return

            # Emit progress (single step for BSR)
            self.emit_progress(1, 1)

            # Success
            self.finished.emit(str(self.output_path))

        except Exception as e:
            self.error.emit(f"Conversion failed: {e}")
