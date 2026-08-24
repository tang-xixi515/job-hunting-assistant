"""
AI服务统一接口定义
所有AI提供商必须实现此接口
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional


class Message:
    """消息结构"""
    def __init__(self, role: str, content: str):
        self.role = role  # 'system', 'user', 'assistant'
        self.content = content
    
    def to_dict(self) -> dict:
        return {"role": self.role, "content": self.content}


class AIServiceInterface(ABC):
    """AI服务统一接口"""
    
    @abstractmethod
    def chat_completion(
        self, 
        messages: List[Dict], 
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        对话补全
        
        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            temperature: 温度参数 (0-1)
            max_tokens: 最大token数
            
        Returns:
            AI回复文本
        """
        pass
    
    @abstractmethod
    def analyze_text(self, text: str, prompt: str) -> Dict:
        """
        文本分析（结构化输出）
        
        Args:
            text: 待分析文本
            prompt: 分析指令
            
        Returns:
            结构化结果字典
        """
        pass
    
    @abstractmethod
    def get_model_info(self) -> Dict:
        """获取当前模型信息"""
        pass


class AIProviderFactory:
    """AI提供商工厂"""
    
    @staticmethod
    def create_provider(provider_name: str, config: dict) -> AIServiceInterface:
        """
        根据配置创建AI提供商实例
        
        Args:
            provider_name: 提供商名称 (openai/gemini/claude/local)
            config: 配置字典
            
        Returns:
            AI服务实例
        """
        if provider_name == 'openai':
            from providers.openai_provider import OpenAIProvider
            return OpenAIProvider(config)
        elif provider_name == 'gemini':
            from providers.gemini_provider import GeminiProvider
            return GeminiProvider(config)
        elif provider_name == 'claude':
            from providers.claude_provider import ClaudeProvider
            return ClaudeProvider(config)
        elif provider_name == 'local':
            from providers.local_llm_provider import LocalLLMProvider
            return LocalLLMProvider(config)
        else:
            raise ValueError(f"未知的AI提供商: {provider_name}")
