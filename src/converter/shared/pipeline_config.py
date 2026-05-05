"""管道配置"""
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class PipelineStep:
    """管道步骤"""
    script: str
    name: str
    required: bool = True


@dataclass
class Pipeline:
    """管道定义"""
    name: str
    steps: list[PipelineStep]


# 配置文件路径 (从 src/converter/shared 向上3层到项目根目录)
PIPELINES_CONFIG_PATH = Path(__file__).parent.parent.parent.parent / "config" / "pipelines.yaml"


def load_pipeline(model_type: str, pipeline_name: str) -> Pipeline:
    """从 YAML 加载管道配置

    Args:
        model_type: 模型类型，如 "qwen"
        pipeline_name: 管道名称，如 "asr", "aligner"

    Returns:
        Pipeline 对象
    """
    with open(PIPELINES_CONFIG_PATH, encoding="utf-8") as f:
        config = yaml.safe_load(f)

    pipeline_data = config[model_type][pipeline_name]
    steps = [PipelineStep(**step) for step in pipeline_data]
    return Pipeline(name=pipeline_name, steps=steps)
