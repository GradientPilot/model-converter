"""Error type definitions for model converter."""
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path


class ErrorType(Enum):
    """Error types for model conversion."""

    FILE_NOT_FOUND = auto()
    INVALID_FORMAT = auto()
    CONVERSION_FAILED = auto()
    SCRIPT_ERROR = auto()
    CANCELLED = auto()
    PERMISSION_DENIED = auto()
    DISK_FULL = auto()


@dataclass
class ConversionError:
    """Details of a conversion error."""

    error_type: ErrorType
    message: str
    script_name: str | None = None
    file_path: Path | None = None
    details: dict = field(default_factory=dict)


class WorkerError(Exception):
    """Worker exception for conversion errors."""

    def __init__(self, error: ConversionError):
        self.error = error
        super().__init__(error.message)
