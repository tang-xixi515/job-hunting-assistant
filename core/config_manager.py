"""
配置管理器
从YAML文件加载配置，支持环境变量覆盖
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: str = "config/ai_providers.yaml"):
        self.config_path = Path(config_path)
        self.config = {}
        self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        if not self.config_path.exists():
            # 如果配置文件不存在，创建示例配置
            self._create_example_config()
            raise FileNotFoundError(
                f"配置文件不存在: {self.config_path}\n"
                f"已创建示例配置文件，请编辑后重试"
            )
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # 用环境变量覆盖敏感信息
        self._apply_env_overrides()
    
    def _create_example_config(self):
        """创建示例配置文件"""
        example_config = {
            'ai': {
                'active_provider': 'openai',
                'providers': {
                    'openai': {
                        'api_key': 'YOUR_OPENAI_API_KEY',
                        'base_url': 'https://api.openai.com/v1',
                        'model': 'gpt-4o'
                    },
                    'gemini': {
                        'api_key': 'YOUR_GEMINI_API_KEY',
                        'model': 'gemini-pro'
                    },
                    'claude': {
                        'api_key': 'YOUR_CLAUDE_API_KEY',
                        'model': 'claude-3-opus-20240229'
                    },
                    'local': {
                        'base_url': 'http://localhost:11434',
                        'model': 'llama3'
                    }
                }
            },
            'storage': {
                'type': 'local',
                'base_path': './data'
            },
            'app': {
                'default_language': 'zh-CN',
                'log_level': 'INFO'
            }
        }
        
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(example_config, f, allow_unicode=True, default_flow_style=False)
    
    def _apply_env_overrides(self):
        """应用环境变量覆盖"""
        # AI API Key可以从环境变量读取
        if os.getenv('OPENAI_API_KEY'):
            if 'ai' in self.config and 'providers' in self.config['ai']:
                self.config['ai']['providers']['openai']['api_key'] = os.getenv('OPENAI_API_KEY')
        
        if os.getenv('GEMINI_API_KEY'):
            if 'ai' in self.config and 'providers' in self.config['ai']:
                self.config['ai']['providers']['gemini']['api_key'] = os.getenv('GEMINI_API_KEY')
        
        if os.getenv('CLAUDE_API_KEY'):
            if 'ai' in self.config and 'providers' in self.config['ai']:
                self.config['ai']['providers']['claude']['api_key'] = os.getenv('CLAUDE_API_KEY')
    
    def get_ai_config(self) -> Dict[str, Any]:
        """获取AI配置"""
        active_provider = self.config.get('ai', {}).get('active_provider', 'openai')
        providers = self.config.get('ai', {}).get('providers', {})
        
        if active_provider not in providers:
            raise ValueError(f"未配置的AI提供商: {active_provider}")
        
        return {
            'provider': active_provider,
            'config': providers[active_provider]
        }
    
    def get_storage_config(self) -> Dict[str, Any]:
        """获取存储配置"""
        return self.config.get('storage', {'type': 'local', 'base_path': './data'})
    
    def get_app_config(self) -> Dict[str, Any]:
        """获取应用配置"""
        return self.config.get('app', {})
    
    def validate(self) -> bool:
        """验证配置是否有效"""
        ai_config = self.get_ai_config()
        provider_config = ai_config['config']
        
        # 检查必需的API Key
        if 'api_key' in provider_config:
            api_key = provider_config['api_key']
            if not api_key or api_key.startswith('YOUR_'):
                print(f"⚠️  警告: {ai_config['provider']} 的 API Key 未配置")
                print(f"   请编辑 {self.config_path} 或设置环境变量")
                return False
        
        return True
