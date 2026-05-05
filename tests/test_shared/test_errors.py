"""Tests for error type definitions."""
import pytest
from pathlib import Path

from converter.shared.errors import ConversionError, ErrorType, WorkerError


def test_error_type_enum_values():
    """Test ErrorType enum values."""
    assert ErrorType.FILE_NOT_FOUND is not None
    assert ErrorType.INVALID_FORMAT is not None
    assert ErrorType.CONVERSION_FAILED is not None
    assert ErrorType.SCRIPT_ERROR is not None
    assert ErrorType.CANCELLED is not None
    assert ErrorType.PERMISSION_DENIED is not None
    assert ErrorType.DISK_FULL is not None


def test_error_type_count():
    """Test ErrorType has all expected members."""
    error_types = list(ErrorType)
    assert len(error_types) == 7


def test_conversion_error_dataclass():
    """Test ConversionError dataclass."""
    error = ConversionError(
        error_type=ErrorType.FILE_NOT_FOUND,
        message="File not found"
    )
    assert error.error_type == ErrorType.FILE_NOT_FOUND
    assert error.message == "File not found"
    assert error.script_name is None
    assert error.file_path is None
    assert error.details == {}


def test_conversion_error_with_all_fields():
    """Test ConversionError with all fields."""
    test_path = Path("/test/model.pt")
    details = {"line": 42, "exit_code": 1}
    error = ConversionError(
        error_type=ErrorType.SCRIPT_ERROR,
        message="Script execution failed",
        script_name="convert.py",
        file_path=test_path,
        details=details
    )
    assert error.error_type == ErrorType.SCRIPT_ERROR
    assert error.message == "Script execution failed"
    assert error.script_name == "convert.py"
    assert error.file_path == test_path
    assert error.details == details


def test_conversion_error_default_details():
    """Test ConversionError has empty dict as default details."""
    error = ConversionError(
        error_type=ErrorType.INVALID_FORMAT,
        message="Invalid format"
    )
    assert error.details == {}


def test_worker_error_init():
    """Test WorkerError initialization."""
    conversion_error = ConversionError(
        error_type=ErrorType.CONVERSION_FAILED,
        message="Conversion failed"
    )
    worker_error = WorkerError(conversion_error)
    assert worker_error.error == conversion_error
    assert str(worker_error) == "Conversion failed"


def test_worker_error_message():
    """Test WorkerError message matches conversion error."""
    conversion_error = ConversionError(
        error_type=ErrorType.PERMISSION_DENIED,
        message="Permission denied"
    )
    worker_error = WorkerError(conversion_error)
    assert worker_error.args[0] == "Permission denied"


def test_worker_error_is_exception():
    """Test WorkerError is a subclass of Exception."""
    assert issubclass(WorkerError, Exception)
