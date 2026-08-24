# Job Hunting Assistant - 跨平台架构设计 v4.1

## 🎯 核心设计理念

**零平台依赖** + **用户自主配置AI API** = 真正的跨平台通用工具

---

## 📐 新架构分层设计

```
┌─────────────────────────────────────────┐
│         用户交互层 (Platform Layer)      │
│  OpenClaw / Trea / WorkBuddy / Web UI   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│       适配器层 (Adapter Layer)           │
│  - openclaw_adapter.py                  │
│  - trea_adapter.py                      │
│  - workbuddy_adapter.py                 │
│  - webui_adapter.py                     │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      核心业务层 (Core Business Layer)    │
│  - resume_generator.py (纯Python)       │
│  - jd_analyzer.py (纯Python)            │
│  - interview_simulator.py (纯Python)    │
│  - offer_comparator.py (纯Python)       │
│  - interview_review_engine.py (纯Python)│
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│     AI服务抽象层 (AI Service Layer)      │
│  - ai_service_interface.py (接口定义)    │
│  - openai_provider.py                   │
│  - gemini_provider.py                   │
│  - claude_provider.py                   │
│  - local_llm_provider.py                │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      数据存储层 (Storage Layer)          │
│  - storage_interface.py (接口定义)       │
│  - local_file_storage.py                │
│  - cloud_storage.py (可选)              │
└─────────────────────────────────────────┘
```

---

## 🔧 关键改进点

### 1. AI服务抽象层（用户自主配置）

**文件**: `config/ai_providers.yaml`

```yaml
# 用户只需修改这个配置文件，即可切换任意AI平台
ai:
  # 当前使用的提供商
  active_provider: openai
  
  # OpenAI配置
  openai:
    api_key: "sk-xxx"  # 用户自己填
    base_url: "https://api.openai.com/v1"
    model: "gpt-4o"
    
  # Gemini配置
  gemini:
    api_key: "xxx"
    model: "gemini-pro"
    
  # Claude配置
  claude:
    api_key: "xxx"
    model: "claude-3-opus"
    
  # 本地LLM配置（如Ollama）
  local:
    base_url: "http://localhost:11434"
    model: "llama3"
```

**核心接口**: `core/ai_service_interface.py`

```python
from abc import ABC, abstractmethod

class AIServiceInterface(ABC):
    """AI服务统一接口"""
    
    @abstractmethod
    def chat_completion(self, messages: list, temperature: float = 0.7) -> str:
        """对话补全"""
        pass
    
    @abstractmethod
    def analyze_text(self, text: str, prompt: str) -> dict:
        """文本分析"""
        pass
```

**提供商实现**: `providers/openai_provider.py`

```python
import openai
from core.ai_service_interface import AIServiceInterface

class OpenAIProvider(AIServiceInterface):
    def __init__(self, config: dict):
        self.client = openai.OpenAI(
            api_key=config['api_key'],
            base_url=config.get('base_url')
        )
        self.model = config['model']
    
    def chat_completion(self, messages: list, temperature: float = 0.7) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
```

---

### 2. 存储抽象层（平台无关）

**核心接口**: `core/storage_interface.py`

```python
from abc import ABC, abstractmethod
from pathlib import Path

class StorageInterface(ABC):
    """存储统一接口"""
    
    @abstractmethod
    def save_file(self, path: str, content: str) -> bool:
        """保存文件"""
        pass
    
    @abstractmethod
    def load_file(self, path: str) -> str:
        """加载文件"""
        pass
    
    @abstractmethod
    def list_files(self, directory: str) -> list:
        """列出文件"""
        pass
```

**本地文件实现**: `storage/local_file_storage.py`

```python
from pathlib import Path
from core.storage_interface import StorageInterface

class LocalFileStorage(StorageInterface):
    def __init__(self, base_path: str = "./data"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def save_file(self, path: str, content: str) -> bool:
        full_path = self.base_path / path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding='utf-8')
        return True
    
    def load_file(self, path: str) -> str:
        full_path = self.base_path / path
        return full_path.read_text(encoding='utf-8')
```

---

### 3. 平台适配器层（插件式）

**OpenClaw适配器**: `adapters/openclaw_adapter.py`

```python
class OpenClawAdapter:
    """OpenClaw平台适配器"""
    
    def trigger_skill(self, skill_name: str):
        # OpenClaw特定的触发逻辑
        pass
    
    def send_message(self, message: str):
        # OpenClaw特定的消息发送
        pass
```

**Web UI适配器**: `adapters/webui_adapter.py`

```python
class WebUIAdapter:
    """Web界面适配器"""
    
    def trigger_skill(self, skill_name: str):
        # Web UI特定的触发逻辑（如HTTP请求）
        pass
    
    def send_message(self, message: str):
        # WebSocket或SSE推送
        pass
```

---

### 4. 核心业务层（纯Python，零依赖）

所有核心脚本都改为**纯Python函数**，不依赖任何平台特定API：

**改造前**（耦合OpenClaw）:
```python
# 直接调用OpenClaw的工具
from openclaw.tools import fetch_file_content
content = fetch_file_content("resume.docx")
```

**改造后**（平台无关）:
```python
# 通过存储接口读取
from core.storage_interface import StorageInterface

def process_resume(storage: StorageInterface):
    content = storage.load_file("resumes/resume.docx")
    # 纯Python处理逻辑
    return analyzed_data
```

---

## 🚀 用户使用流程

### 首次使用（5分钟配置）

**步骤1: 克隆项目**
```bash
git clone https://github.com/xxx/job-hunting-assistant.git
cd job-hunting-assistant
```

**步骤2: 安装依赖**
```bash
py -m pip install -r requirements.txt
```

**步骤3: 配置AI提供商**
```bash
# 复制配置模板
cp config/ai_providers.example.yaml config/ai_providers.yaml

# 编辑配置文件，填入你的API Key
vim config/ai_providers.yaml
```

**步骤4: 选择运行方式**

**方式A: 命令行模式**
```bash
py main.py --mode cli
```

**方式B: Web UI模式**
```bash
py main.py --mode web
# 浏览器打开 http://localhost:8080
```

**方式C: 集成到OpenClaw/Trea等平台**
```bash
# 按照各平台的skill安装指南操作
```

---

## 💡 优势对比

| 维度 | 旧架构（v3.2） | 新架构（v4.1） |
|------|--------------|--------------|
| **平台依赖** | ❌ 强耦合OpenClaw | ✅ 零依赖，纯Python |
| **AI配置** | ❌ 硬编码 | ✅ 用户自主配置YAML |
| **可扩展性** | ❌ 改代码才能换平台 | ✅ 加适配器即可 |
| **部署难度** | ❌ 需要OpenClaw环境 | ✅ pip install即可 |
| **维护成本** | ❌ 每个平台都要改 | ✅ 核心逻辑不变 |
| **用户自由度** | ❌ 只能用OpenClaw | ✅ 任意AI平台任选 |

---

## 📦 目录结构（v4.1）

```
job-hunting-assistant/
├── SKILL.md                       # 技能主文件（AI 读取入口，≤500行）
├── README-v4.1.md                 # 项目说明（英文 landing）
├── 使用说明书.md                   # 中文使用说明书（使用者版）
├── main.py                        # 主入口：CLI / Web 模式
├── requirements.txt / install.sh
├── config/                        # AI 提供商配置（ai_providers.yaml 为占位，发布包已排除）
│   ├── ai_providers.example.yaml
│   └── ai_providers.yaml
├── core/                          # 核心抽象层（纯 Python）
│   ├── ai_service_interface.py
│   ├── config_manager.py
│   └── storage_interface.py
├── providers/                     # AI 提供商实现
│   ├── openai_provider.py / gemini_provider.py / claude_provider.py / local_llm_provider.py
│   └── __init__.py
├── web/                           # Flask Web 应用（12 大模块）
│   ├── app.py / store.py / __init__.py
│   └── templates/                 # 各模块页 + 简历排版页 + 模板画廊页
├── modules/                       # 独立子模块 / 纯前端
│   ├── web-app/                   # 零安装主入口（index.html + resume-templates.html + quiz.html）
│   ├── career-planning/           # 职业规划子技能
│   └── question-bank/             # 离线题库子技能（quiz.html + beisen.json + SKILL.md）
├── scripts/                       # 精确计算脚本（JD/面试/复盘/Offer/简历生成）
│   ├── jd_analyzer.py / interview_simulator.py / interview_simulator_full.py
│   ├── interview_review_engine.py / offer_comparator.py
│   ├── resume_generator.py / generate_resume_docx.js
├── references/                    # 按需加载参考文档（一层，不嵌套）
│   ├── ARCHITECTURE-v4.1.md / SHARING-GUIDE.md / changelog.md / resume-guide.md
├── assets/                        # 模板 / 素材库
│   └── interview-notes.md
├── platform-adapters/             # 平台适配指南
│   ├── README.md / openclaw.md / trea.md / workbuddy.md
└── data/                          # 运行时数据（发布包已排除，首次运行自动生成）
    ├── profile.json / schedule.json / sessions/
```

---

## 🎯 实施计划

### Phase 1: 重构核心层（1-2天）
- [ ] 提取AI服务接口
- [ ] 提取存储接口
- [ ] 改造所有核心脚本为纯Python函数

### Phase 2: 实现提供商（1天）
- [ ] OpenAI提供商
- [ ] Gemini提供商
- [ ] Claude提供商
- [ ] 本地LLM提供商（Ollama）

### Phase 3: 实现适配器（2天）
- [ ] OpenClaw适配器
- [ ] Web UI适配器
- [ ] 命令行适配器

### Phase 4: 配置系统（1天）
- [ ] YAML配置解析
- [ ] 环境变量支持
- [ ] 配置验证

### Phase 5: 测试与文档（1天）
- [ ] 单元测试
- [ ] 集成测试
- [ ] 用户文档

---

## 💰 成本估算

**开发时间**: 6-7天  
**人力**: 1人全职  

**收益**:
- ✅ 支持任意AI平台（OpenAI/Gemini/Claude/本地LLM）
- ✅ 支持任意部署方式（CLI/Web/集成到现有平台）
- ✅ 维护成本降低80%（核心逻辑只写一次）
- ✅ 用户群体扩大10倍+（不再局限于OpenClaw用户）

---

**这就是真正的跨平台、用户友好的架构！** 🚀
