"""
本地大模型提供商实现
通过 OpenAI 兼容协议连接本地推理服务（如 Ollama / LM Studio / vLLM）。
默认指向 http://localhost:11434（Ollama）。
"""

import json
from typing import List, Dict, Optional

from core.ai_service_interface import AIServiceInterface

try:
    from openai import OpenAI
    _HAS_SDK = True
except ImportError:
    _HAS_SDK = False


class LocalLLMProvider(AIServiceInterface):
    """本地大模型提供商（OpenAI 兼容协议）"""

    def __init__(self, config: dict):
        self.config = config or {}
        self.base_url = self.config.get('base_url', 'http://localhost:11434')
        self.model = self.config.get('model', 'llama3')
        self.api_key = self.config.get('api_key') or 'not-needed'
        self._client = None
        if _HAS_SDK:
            # 本地服务通常不需要真实 key，给个占位即可
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def _ensure(self):
        if not _HAS_SDK:
            raise RuntimeError("未安装 openai 库，请运行: pip install openai")
        if self._client is None:
            raise RuntimeError("OpenAI 兼容客户端初始化失败")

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
        try:
            resp = self._client.chat.completions.create(**kwargs)
            return resp.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"连接本地模型失败（{self.base_url}）：{e}")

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
        return {"provider": "local", "model": self.model, "base_url": self.base_url}
