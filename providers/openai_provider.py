"""
OpenAI 提供商实现
兼容任何 OpenAI 协议的端点（OpenAI 官方 / Azure / 兼容网关）。
"""

import json
from typing import List, Dict, Optional

from core.ai_service_interface import AIServiceInterface

try:
    from openai import OpenAI
    _HAS_SDK = True
except ImportError:
    _HAS_SDK = False


class OpenAIProvider(AIServiceInterface):
    """OpenAI 提供商"""

    def __init__(self, config: dict):
        self.config = config or {}
        self.api_key = self.config.get('api_key')
        self.base_url = self.config.get('base_url', 'https://api.openai.com/v1')
        self.model = self.config.get('model', 'gpt-4o')
        self._client = None
        if _HAS_SDK and self.api_key and not str(self.api_key).startswith('YOUR_'):
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def _ensure(self):
        if not _HAS_SDK:
            raise RuntimeError("未安装 openai 库，请运行: pip install openai")
        if self._client is None:
            raise RuntimeError("API Key 未配置，请在配置页填写后重试")

    def chat_completion(
        self,
        messages: List[Dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> str:
        self._ensure()
        kwargs = dict(model=self.model, messages=messages, temperature=temperature)
        if max_tokens:
            kwargs['max_tokens'] = max_tokens
        resp = self._client.chat.completions.create(**kwargs)
        return resp.choices[0].message.content

    def analyze_text(self, text: str, prompt: str) -> Dict:
        messages = [
            {"role": "system", "content": "你是一个结构化分析助手，请严格只输出 JSON，不要 Markdown 代码块。"},
            {"role": "user", "content": f"{prompt}\n\n待分析内容：\n{text}"},
        ]
        raw = self.chat_completion(messages, temperature=0.3)
        try:
            return json.loads(raw)
        except Exception:
            return {"raw": raw}

    def get_model_info(self) -> Dict:
        return {"provider": "openai", "model": self.model, "base_url": self.base_url}
