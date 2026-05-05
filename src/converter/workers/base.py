"""Base Worker 基类 - 所有转换 Worker 的抽象基类"""
import abc
from abc import abstractmethod
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from converter.shared.errors import ConversionError


class QObjectABCMeta(abc.ABCMeta, type(QObject)):
    """Combined metaclass for QObject and ABC to avoid conflict."""
    
    def __new__(mcls, name, bases, namespace, **kw):
        cls = super().__new__(mcls, name, bases, namespace, **kw)
        abc._abc_init(cls)
        return cls
    
    def __call__(cls, *args, **kw):
        if cls.__abstractmethods__:
            raise TypeError(
                f"Can't instantiate abstract class {cls.__name__} without "
                f"an implementation for abstract methods {set(cls.__abstractmethods__)}"
            )
        return super().__call__(*args, **kw)


class BaseWorker(QObject, metaclass=QObjectABCMeta):
    """
    所有转换 Worker 的抽象基类。
    
    提供公共信号、取消功能和错误处理辅助方法。
    子类必须实现 run() 方法。
    """
    
    # 公共信号
    finished = Signal(str)  # output_path
    error = Signal(str)  # error_message
    log_message = Signal(str)  # log_line
    progress_updated = Signal(int, int)  # current, total
    cancelled = Signal()  # 取消完成
    
    def __init__(self, output_path: Path):
        """初始化 Worker。
        
        Args:
            output_path: 转换输出路径
        """
        super().__init__()
        self.output_path = Path(output_path)
        self._is_cancelled = False
    
    @abstractmethod
    def run(self) -> None:
        """子类实现具体转换逻辑。
        
        应该在适当的地方调用 check_cancelled() 来检查取消状态。
        """
        pass
    
    def cancel(self) -> None:
        """请求取消转换。"""
        self._is_cancelled = True
    
    def check_cancelled(self) -> bool:
        """检查是否被取消，如果取消则发送信号并返回 True。
        
        Returns:
            bool: 如果已取消返回 True，否则返回 False
        """
        if self._is_cancelled:
            self.cancelled.emit()
            return True
        return False
    
    def emit_log(self, message: str) -> None:
        """发送日志消息。
        
        Args:
            message: 日志消息内容
        """
        self.log_message.emit(message)
    
    def emit_progress(self, current: int, total: int) -> None:
        """发送进度更新。
        
        Args:
            current: 当前进度
            total: 总进度
        """
        self.progress_updated.emit(current, total)
    
    def emit_error(self, error: ConversionError) -> None:
        """发送错误。
        
        Args:
            error: ConversionError 对象
        """
        self.error.emit(error.message)
