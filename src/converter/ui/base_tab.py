"""Tab 基类 - 提供公共线程管理和取消功能"""
import abc
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QThread, Slot, QObject
from PySide6.QtWidgets import QWidget, QMessageBox

from converter.workers.base import BaseWorker
from converter.ui.widgets import ProgressWidget


class QWidgetABCMeta(abc.ABCMeta, type(QWidget)):
    """Combined metaclass for QWidget and ABC to avoid conflict."""
    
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


class BaseConversionTab(QWidget, ABC, metaclass=QWidgetABCMeta):
    """转换 Tab 的抽象基类.
    
    提供公共的线程管理、信号连接和取消功能.
    子类需要实现抽象方法来提供具体功能.
    """
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._worker: Optional[BaseWorker] = None
        self._thread: Optional[QThread] = None
        self._progress: Optional[ProgressWidget] = None
        self._convert_btn = None
        
        self._setup_ui()
        self._connect_signals()
    
    @abstractmethod
    def _setup_ui(self) -> None:
        """子类设置 UI 布局.
        
        子类应该在此方法中创建 UI 组件并设置布局.
        """
        pass
    
    @abstractmethod
    def _connect_signals(self) -> None:
        """子类连接信号.
        
        子类应该在此方法中连接 UI 组件的信号到对应的槽函数.
        """
        pass
    
    @abstractmethod
    def _create_worker(self) -> BaseWorker:
        """子类创建对应的 Worker.
        
        Returns:
            BaseWorker: 具体类型的 Worker 实例
        """
        pass
    
    @abstractmethod
    def validate_inputs(self) -> tuple[bool, str]:
        """子类验证输入.
        
        Returns:
            tuple[bool, str]: (是否有效, 错误消息)
        """
        pass
    
    @abstractmethod
    def set_ui_enabled(self, enabled: bool) -> None:
        """子类启用/禁用 UI 元素.
        
        Args:
            enabled: True 启用, False 禁用
        """
        pass
    
    def start_conversion(self) -> None:
        """开始转换流程.
        
        1. 验证输入
        2. 创建 Worker 和 QThread
        3. 连接信号
        4. 禁用 UI
        5. 启动线程
        """
        is_valid, error_msg = self.validate_inputs()
        if not is_valid:
            QMessageBox.warning(self, "输入错误", error_msg)
            return
        
        if self._progress:
            self._progress.clear()
            self._progress.append_log("开始转换...")
        
        # 创建 worker 和 thread
        self._worker = self._create_worker()
        self._thread = QThread()
        self._worker.moveToThread(self._thread)
        
        # 连接信号
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._on_finished)
        self._worker.error.connect(self._on_error)
        self._worker.cancelled.connect(self._on_cancelled)
        
        if self._progress:
            self._worker.log_message.connect(self._progress.append_log)
            self._worker.progress_updated.connect(self._progress.set_progress)
        
        self.set_ui_enabled(False)
        self._thread.start()
    
    def cancel_conversion(self) -> None:
        """取消正在进行的转换.
        
        向 Worker 发送取消信号,Worker 会在适当的检查点响应取消请求.
        """
        if self._worker:
            self._worker.cancel()
    
    @Slot(str)
    def _on_finished(self, output_path: str) -> None:
        """转换完成回调.
        
        Args:
            output_path: 转换输出的路径
        """
        self._cleanup_thread()
        self.set_ui_enabled(True)
        if self._progress:
            self._progress.append_log(f"转换完成!: {output_path}")
        QMessageBox.information(self, "成功", f"转换完成!\n\n输出: {output_path}")
    
    @Slot(str)
    def _on_error(self, message: str) -> None:
        """转换错误回调.
        
        Args:
            message: 错误消息
        """
        self._cleanup_thread()
        self.set_ui_enabled(True)
        if self._progress:
            self._progress.append_log(f"错误: {message}")
        QMessageBox.critical(self, "错误", f"转换失败:\n{message}")
    
    @Slot()
    def _on_cancelled(self) -> None:
        """转换被取消回调."""
        self._cleanup_thread()
        self.set_ui_enabled(True)
        if self._progress:
            self._progress.append_log("转换已被取消")
        QMessageBox.information(self, "已取消", "转换已被取消")
    
    def _cleanup_thread(self) -> None:
        """清理线程和 Worker.
        
        正确地退出 QThread 并清理 Worker 引用.
        """
        if self._thread:
            self._thread.quit()
            self._thread.wait()
            self._thread = None
        self._worker = None
