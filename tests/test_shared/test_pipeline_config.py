"""Pipeline config tests"""
import pytest
from converter.shared.pipeline_config import (
    Pipeline,
    PipelineStep,
    load_pipeline,
)


class TestPipelineStep:
    """Test PipelineStep dataclass"""

    def test_create_step(self):
        """测试创建步骤"""
        step = PipelineStep(script="test.py", name="测试步骤")
        assert step.script == "test.py"
        assert step.name == "测试步骤"
        assert step.required is True

    def test_create_optional_step(self):
        """测试创建可选步骤"""
        step = PipelineStep(script="test.py", name="测试步骤", required=False)
        assert step.required is False


class TestPipeline:
    """Test Pipeline dataclass"""

    def test_create_pipeline(self):
        """测试创建管道"""
        steps = [
            PipelineStep(script="01-test.py", name="步骤1"),
            PipelineStep(script="02-test.py", name="步骤2"),
        ]
        pipeline = Pipeline(name="test", steps=steps)
        assert pipeline.name == "test"
        assert len(pipeline.steps) == 2


class TestLoadPipeline:
    """Test load_pipeline function"""

    def test_load_asr_pipeline(self):
        """测试加载 ASR 管道"""
        pipeline = load_pipeline("qwen", "asr")
        assert pipeline.name == "asr"
        assert len(pipeline.steps) == 7
        assert pipeline.steps[0].script == "01-asr-encoder-frontend.py"
        assert pipeline.steps[0].name == "导出 ASR 编码器前端"

    def test_load_aligner_pipeline(self):
        """测试加载 Aligner 管道"""
        pipeline = load_pipeline("qwen", "aligner")
        assert pipeline.name == "aligner"
        assert len(pipeline.steps) == 8
        assert pipeline.steps[0].script == "00-export-mel-filters.py"
        assert pipeline.steps[0].name == "导出 Mel 滤波器"

    def test_pipeline_steps_order(self):
        """测试管道步骤顺序正确"""
        pipeline = load_pipeline("qwen", "asr")
        scripts = [step.script for step in pipeline.steps]
        expected = [
            "01-asr-encoder-frontend.py",
            "02-asr-encoder-backend.py",
            "03-optimize-asr-encoder.py",
            "04-quantize-asr-encoder.py",
            "05-export-asr-decoder-hf.py",
            "06-convert-asr-decoder-gguf.py",
            "07-quantize-asr-decoder-gguf.py",
        ]
        assert scripts == expected
