# WorkBuddy 平台适配模板

> **状态**：本文件是**适配模板**，尚未填完。本包的通用设计目标是「任何平台的用户都能自行补全适配」，因此下方用 `[填写]` 标出的地方，请按你自己的 WorkBuddy 环境填入即可。也可以直接参考 `openclaw.md` 作为范例。
> 通用适配原则与步骤见同级 `README.md`。

---

## 1. WorkBuddy 的 Skill 规范（请核对后填写）

- Skill 文件格式：本包已带符合要求的 `SKILL.md`（含 `name` / `description` / `version` 等 frontmatter）。
- 触发条件：沿用 `SKILL.md` 里定义的关键词（找工作 / 简历 / 面试 / offer / 刷题 等）即可，通常无需改动。
- 工具调用语法：请填写 WorkBuddy 中调用工具/技能的实际方式，例如 `<skill>{"id":"..."}</skill>` 或函数调用格式。
- 数据存储机制：请填写 WorkBuddy 的持久化方式（本地记忆目录 / 云端等），并据此把 `SKILL.md` 中提到的 `memory/job-hunting/` 映射到真实路径。

## 2. 工具能力映射表（必填）

把 `SKILL.md` 用到的「能力」映射到 WorkBuddy 的实际工具。缺失的能力按「通用适配原则」降级。

| 功能需求 | 必需性 | OpenClaw 参考实现 | WorkBuddy 实际映射 `[填写]` | 降级方案（若无） |
|---------|--------|--------------|--------------------------|----------------|
| 文档生成 (.docx) | 必需 | `docx` skill | `[填写：如 WorkBuddy 的文档生成能力]` | 输出纯文本 / Markdown，用户自行排版 |
| PDF 转换 | 必需 | `pdf` skill | `[填写]` | 用平台打印/导出，或仅交付 docx |
| 表格生成 (.xlsx) | 必需 | `xlsx` skill | `[填写]` | 输出 Markdown 表格，用户自行转换 |
| 文件读取 | 必需 | `fetch-file-content` | `[填写：读取用户上传文件的能力]` | 请用户直接粘贴文本 |
| AI 对话能力 | 必需 | 内置 AI | 内置 AI（通常无需映射） | — |
| 网页抓取 | 推荐 | `browser-automation` / `web_fetch` | `[填写]` | 请用户粘贴 JD 文本 |
| 任务调度 | 推荐 | `cron-job` | `[填写]` | 不提供自动提醒，输出提醒清单 |

## 3. 安装步骤（请按实际填写）

```bash
# 示例：把本文件夹放入 WorkBuddy 的 skills 目录
unzip job-hunting-assistant.zip -d ~/.workbuddy/skills/
# 或运行包内 install.sh（脚本已能识别 WorkBuddy 目录）
```

## 4. 已知问题与解决方案

- `[填写：例如某能力在 WorkBuddy 下名称不同、或需额外授权等]`

## 5. 使用示例

- `[填写：在 WorkBuddy 中触发与对话的样例]`

---

## 参考资源

- 本包通用适配原则：`platform-adapters/README.md`
- OpenClaw 完整范例：`platform-adapters/openclaw.md`
- 人类用户手册（零依赖独立运行）：根目录《使用说明书.md》

## 贡献者

欢迎补全本文件后提交 PR，让更多 WorkBuddy 用户开箱即用！
