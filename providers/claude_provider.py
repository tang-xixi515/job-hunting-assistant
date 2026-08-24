"""
Claude (Anthropic) 提供商实现
"""

import json
from typing import List, Dict, Optional

from core.ai_service_interface import AIServiceInterface

try:
    import anthropic
    _HAS_SDK = True
except ImportError:
    _HAS_SDK = False


class ClaudeProvider(AIServiceInterface):
    """Claude 提供商"""

    def __init__(self, config: dict):
        self.config = config or {}
        self.api_key = self.config.get('api_key')
        self.model = self.config.get('model', 'claude-3-5-sonnet-20240620')
        self._client = None
        if _HAS_SDK and self.api_key and not str(self.api_key).startswith('YOUR_'):
            self._client = anthropic.Anthropic(api_key=self.api_key)

    def _ensure(self):
        if not _HAS_SDK:
            raise RuntimeError("未安装 anthropic 库，请运行: pip install anthropic")
        if self._client is None:
            raise RuntimeError("API Key 未配置，请在配置页填写后重试")

    def chat_completion(
        self,
        messages: List[Dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> str:
        self._ensure()
        system = None
        msgs = []
        for m in messages:
            if m['role'] == 'system':
                system = m['content']
            else:
                msgs.append({"role": m['role'], "content": m['content']})
        kwargs = dict(
            model=self.model,
            messages=msgs,
            max_tokens=max_tokens or 1024,
            temperature=temperature,
        )
        if system:
            kwargs['system'] = system
        resp = self._client.messages.create(**kwargs)
        return resp.content[0].text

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
        return {"provider": "claude", "model": self.model}
