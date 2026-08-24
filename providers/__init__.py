"""
AI 提供商包

各提供商均实现 core.ai_service_interface.AIServiceInterface 接口，
由 core.ai_service_interface.AIProviderFactory 根据配置动态加载。

本地未配置 API Key 时，各 Provider 不会真正联网，调用 chat_completion
会给出明确的 RuntimeError 提示；Web 层会捕获并降级为演示模式。
"""

from core.ai_service_interface import AIServiceInterface, Message  # noqa: F401

__all__ = [
    "OpenAIProvider",
    "GeminiProvider",
    "ClaudeProvider",
    "LocalLLMProvider",
]
