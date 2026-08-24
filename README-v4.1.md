# 🎯 Job Hunting Assistant v4.1

**一站式求职超级助手 - 完全跨平台、用户自主配置AI API**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## ✨ 特性

- ✅ **零平台依赖** - 纯Python实现，可在任何环境运行
- ✅ **用户自主配置AI** - 支持OpenAI/Gemini/Claude/本地LLM
- ✅ **多种运行模式** - CLI命令行 / Web界面 / 平台适配器
- ✅ **完整求职流程** - 职业规划→简历→JD分析→面试→Offer比较
- ✅ **离线题库** - 727道北森测评题，双击即可刷题
- ✅ **引导式复盘** - 7大维度40+问题深度回顾真实面试

---

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/job-hunting-assistant.git
cd job-hunting-assistant
```

### 2. 安装依赖

```bash
py -m pip install -r requirements.txt
```

> 📦 发布版 zip 已剔除 `node_modules/`（源码随附 `package.json`，如需重建前端依赖运行 `npm install` 即可），以控制包体体积。

### 3. 配置AI提供商

```bash
# 复制配置模板
cp config/ai_providers.example.yaml config/ai_providers.yaml

# 编辑配置文件，填入你的API Key
vim config/ai_providers.yaml
```

**支持的AI提供商**：
- OpenAI (GPT-4o / GPT-3.5)
- Google Gemini
- Anthropic Claude
- 本地LLM (Ollama / LM Studio等)

### 4. 选择运行模式

#### 模式A: 命令行交互
```bash
py main.py --mode cli
```

#### 模式B: Web界面
```bash
py main.py --mode web
# 浏览器打开 http://localhost:8080
```

#### 模式C: 集成到现有平台
```bash
# 按照各平台的skill安装指南操作
# 参考 docs/PLATFORM-INTEGRATION.md
```

---

## 📋 功能模块

### 1. 🧭 生活驱动职业规划
- 15题引导式对话
- A/B类职业推荐
- 3年成长路径规划

### 2. 📝 测评题库刷题
- 内置727道北森测评题
- 双击 `求职助手/modules/web-app/quiz.html` 即可使用
- 支持导入自定义题库

### 3. 📄 智能简历生成
- 双模式输入（上传文件/口语化描述）
- 3种格式输出（txt/docx/pdf）
- STAR法则自动应用

### 4. 🔍 JD智能分析
- 提取硬技能/软技能/经验/学历
- 关键词TOP 20
- 优先级排序

### 5. 🎤 交互式面试模拟
- 逐轮问答
- AI实时评估打分
- 完整复盘报告

### 6. 📝 真实面试复盘
- 7大维度40+结构化问题
- Markdown详细报告 + JSON数据
- 行动项清单

### 7. ⚖️ Offer科学比较
- 4种决策方法（加权评分/决策树/成本效益/价值观匹配）
- SWOT分析
- 综合对比报告

---

## 🏗️ 架构设计

```
┌─────────────────────────────────┐
│     用户交互层 (CLI/Web/Adapter) │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│      核心业务层 (纯Python)       │
│  - resume_generator.py          │
│  - jd_analyzer.py               │
│  - interview_simulator.py       │
│  - interview_review_engine.py   │
│  - offer_comparator.py          │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│   AI服务抽象层 (用户自主配置)     │
│  - OpenAI / Gemini / Claude     │
│  - Local LLM (Ollama等)         │
└─────────────────────────────────┘
```

详见 [docs/ARCHITECTURE-v4.1.md](docs/ARCHITECTURE-v4.1.md)

---

## 📂 目录结构

```
job-hunting-assistant/
├── config/                    # 配置目录
│   └── ai_providers.example.yaml
├── core/                      # 核心层
│   ├── ai_service_interface.py
│   ├── storage_interface.py
│   └── config_manager.py
├── providers/                 # AI提供商实现
│   ├── openai_provider.py
│   ├── gemini_provider.py
│   ├── claude_provider.py
│   └── local_llm_provider.py
├── scripts/                   # 业务脚本
│   ├── resume_generator.py
│   ├── jd_analyzer.py
│   ├── interview_simulator_full.py
│   ├── interview_review_engine.py
│   └── offer_comparator.py
├── modules/                   # 独立模块
│   ├── career-planning/
│   └── question-bank/
├── web/                       # Web UI
├── adapters/                  # 平台适配器
├── data/                      # 数据存储
├── docs/                      # 文档
├── main.py                    # 主入口
├── requirements.txt           # Python依赖
└── README.md                  # 本文件
```

---

## 💡 使用示例

### 示例1: 命令行模式生成简历

```bash
py main.py --mode cli
# 选择 "2. 简历生成"
# 按提示输入经历描述
# 自动生成 resume_v1.txt/docx/pdf
```

### 示例2: 面试复盘

```bash
py main.py --mode cli
# 选择 "5. 面试复盘"
# 回答7大维度的引导性问题
# 生成详细复盘报告和行动项清单
```

### 示例3: 刷题

```bash
# Windows: 双击 求职助手/modules/web-app/quiz.html
# Mac/Linux: open 求职助手/modules/web-app/quiz.html
```

---

## 🔧 开发指南

### 添加新的AI提供商

1. 在 `providers/` 目录创建新文件，如 `providers/mistral_provider.py`
2. 实现 `AIServiceInterface` 接口
3. 在 `core/ai_service_interface.py` 的 `AIProviderFactory` 中注册

### 添加新的业务功能

1. 在 `scripts/` 目录创建新脚本
2. 确保只依赖 `core/` 层的接口
3. 在 `main.py` 中添加菜单项

详见 [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)

---

## 📄 许可证

MIT License

---

## 🙏 致谢

- OpenAI / Google / Anthropic - AI服务提供商
- 北森测评 - 题库数据来源
- 所有贡献者 - 感谢你们的付出

---

**祝你求职顺利！** 🎉✨
