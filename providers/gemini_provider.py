"""
Gemini (Google) 提供商实现
"""

import json
from typing import List, Dict, Optional

from core.ai_service_interface import AIServiceInterface

try:
    import google.generativeai as genai
    _HAS_SDK = True
except ImportError:
    _HAS_SDK = False


class GeminiProvider(AIServiceInterface):
    """Gemini 提供商"""

    def __init__(self, config: dict):
        self.config = config or {}
        self.api_key = self.config.get('api_key')
        self.model = self.config.get('model', 'gemini-1.5-pro')
        self._model = None
        if _HAS_SDK and self.api_key and not str(self.api_key).startswith('YOUR_'):
            genai.configure(api_key=self.api_key)
            self._model = genai.GenerativeModel(self.model)

    def _ensure(self):
        if not _HAS_SDK:
            raise RuntimeError("未安装 google-generativeai，请运行: pip install google-generativeai")
        if self._model is None:
            raise RuntimeError("API Key 未配置，请在配置页填写后重试")

    def chat_completion(
        self,
        messages: List[Dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> str:
        self._ensure()
        system_text = ""
        chat_msgs = []
        for m in messages:
            if m['role'] == 'system':
                system_text = m['content']
            else:
                chat_msgs.append({"role": m['role'], "parts": [m['content']]})
        if system_text and chat_msgs:
            chat_msgs[0]['parts'] = [system_text + "\n\n" + chat_msgs[0]['parts'][0]]
        gen_cfg = {}
        if temperature is not None:
            gen_cfg['temperature'] = temperature
        if max_tokens:
            gen_cfg['max_output_tokens'] = max_tokens
        resp = self._model.generate_content(
            [{"role": m["role"], "parts": m["parts"]} for m in chat_msgs],
            generation_config=gen_cfg,
        )
        return resp.text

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
        return {"provider": "gemini", "model": self.model}
