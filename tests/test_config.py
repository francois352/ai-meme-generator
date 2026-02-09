"""Tests for configuration module."""

from src.config import MODEL_REGISTRY, AgentConfig, ModelConfig


class TestModelRegistry:
    """Test suite for MODEL_REGISTRY."""

    def test_has_expected_models(self):
        expected = {"Claude", "Deepseek", "OpenAI"}
        assert set(MODEL_REGISTRY.keys()) == expected

    def test_all_entries_are_model_config(self):
        for name, config in MODEL_REGISTRY.items():
            assert isinstance(config, ModelConfig), f"{name} is not a ModelConfig"

    def test_all_have_model_id(self):
        for name, config in MODEL_REGISTRY.items():
            assert config.model_id, f"{name} missing model_id"

    def test_all_have_env_var_name(self):
        for name, config in MODEL_REGISTRY.items():
            assert config.env_var_name, f"{name} missing env_var_name"

    def test_deepseek_has_base_url(self):
        assert MODEL_REGISTRY["Deepseek"].base_url is not None

    def test_deepseek_vision_disabled(self):
        assert MODEL_REGISTRY["Deepseek"].supports_vision is False

    def test_claude_and_openai_vision_enabled(self):
        assert MODEL_REGISTRY["Claude"].supports_vision is True
        assert MODEL_REGISTRY["OpenAI"].supports_vision is True


class TestAgentConfig:
    """Test suite for AgentConfig defaults."""

    def test_default_values(self):
        config = AgentConfig()
        assert config.max_actions_per_step == 5
        assert config.max_failures == 5
        assert config.max_steps == 30
        assert config.headless is True

    def test_custom_values(self):
        config = AgentConfig(max_failures=10, headless=False)
        assert config.max_failures == 10
        assert config.headless is False
