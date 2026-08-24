# OpenClaw 平台适配指南

## 概述

本文档说明如何在 OpenClaw 平台上使用 Job Hunting Assistant Skill。

## 前置条件

确保你的 OpenClaw 环境已安装以下技能：

### 必需技能
- ✅ `docx` - 用于生成简历 Word 文档
- ✅ `pdf` - 用于将简历转换为 PDF
- ✅ `xlsx` - 用于生成 Offer 对比表
- ✅ `fetch-file-content` - 用于读取用户上传的简历文件

### 推荐技能
- ✅ `browser-automation` - 用于从招聘网站抓取岗位信息
- ✅ `web_fetch` - 用于轻量级网页内容抓取
- ✅ `cron-job` - 用于设置面试提醒

### 可选技能（待集成）
- ⏳ 职业规划 skill - 用于职业规划咨询
- ⏳ 测评题库 skill - 用于测评练习

**检查方法**：
```bash
ls ~/.openclaw/skills/ | grep -E "docx|pdf|xlsx|fetch-file|browser|cron"
```

## 安装步骤

1. **复制 Skill 文件**
   ```bash
   cp -r job-hunting-assistant/ ~/.openclaw/workspace/skills/
   ```

2. **验证目录结构**
   ```bash
   tree ~/.openclaw/workspace/skills/job-hunting-assistant/
   ```
   应包含：
   - `SKILL.md` - 主技能文件
   - `README.md` - 开发文档
   - `docs/` - 详细文档
   - `templates/` - 模板文件
   - `memory-structure/` - 数据结构定义
   - `platform-adapters/` - 平台适配指南

3. **重启 OpenClaw Gateway**（如果需要）
   ```bash
   openclaw gateway restart
   ```

## 触发方式

### 显式触发
在对话中使用 `<skill>` 标签：
```
<skill>{"id":"job-hunting-assistant","name":"job-hunting-assistant"}</skill>
```

或使用关键词：
- "启动求职助手"
- "打开求职管家"

### 隐式触发（关键词匹配）
当消息中包含以下关键词时自动触发：
- 求职相关："找工作"、"求职"、"投简历"、"面试"、"offer"
- 简历相关："帮我改简历"、"生成简历"、"优化简历"
- 面试相关："模拟面试"、"面试准备"、"面试题"
- Offer相关："比较offer"、"选择offer"、"offer对比"

## 工具调用映射

| 功能需求 | OpenClaw 工具 | 调用方式 |
|---------|--------------|----------|
| 生成 Word 文档 | `docx` skill | 直接调用，传入内容 |
| 转换为 PDF | `pdf` skill | 先生成 docx，再转换 |
| 生成 Excel 表格 | `xlsx` skill | 直接调用，传入数据 |
| 读取本地文件 | `fetch-file-content` skill | 传入文件路径 |
| 网页抓取 | `browser-automation` / `web_fetch` | 传入 URL |
| 定时提醒 | `cron-job` skill | 配置定时任务 |

## 数据存储

所有求职相关数据保存在 `~/.openclaw/workspace/memory/job-hunting/` 目录下：

```
memory/job-hunting/
├── profile.md              # 个人基本信息
├── progress.json           # 求职进度状态
├── resumes/                # 生成的简历文件
├── jobs/                   # 岗位信息
├── interviews/             # 面试记录
├── offers/                 # Offer 信息
└── companies/              # 公司评价
```

**注意**：OpenClaw 的 memory 目录位置可能因配置而异，请根据实际情况调整。

## 已知限制

1. **语音识别**：OpenClaw 目前没有内置 ASR 工具，第一期仅支持文字版面试模拟
   - 变通方案：用户可使用输入法语音转文字功能

2. **招聘网站 API**：国内主流招聘平台大多不提供公开 API
   - 当前方案：使用 `browser-automation` 或 `web_fetch` 抓取
   - 注意：部分网站可能有反爬机制

3. **公司评价数据**：看准网、脉脉等平台反爬严格
   - 当前方案：指导用户自查 + 结构化整理

## 故障排查

### 问题1：Skill 未触发
**可能原因**：
- 关键词不匹配
- Skill 文件未正确放置

**解决方法**：
- 尝试显式调用：`<skill>{"id":"job-hunting-assistant","name":"job-hunting-assistant"}</skill>`
- 检查文件路径是否正确

### 问题2：工具调用失败
**可能原因**：
- 依赖技能未安装
- 工具名称不匹配

**解决方法**：
- 运行 `ls ~/.openclaw/skills/` 检查必需技能是否已安装
- 参考本文档的"工具调用映射"章节

### 问题3：数据未持久化
**可能原因**：
- memory 目录权限问题
- 文件写入失败

**解决方法**：
- 检查 `~/.openclaw/workspace/memory/` 目录是否存在且可写
- 查看 OpenClaw 日志获取详细错误信息

## 更新日志

详见 `docs/changelog.md`

## 贡献指南

如果你发现适配问题或有改进建议，欢迎提交 PR 或 Issue。
