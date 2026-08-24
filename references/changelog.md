# 版本更新日志

## v4.1（2026-08-20）· 产品反馈修订版
- 按产品评审 5 条建议做工程修订：①统一模块编号（模块一/二/三 + 子模块 1.1~3.3，消除模块0/0.5 混编）；②简历"产出后自检"加 🔴 CHECKPOINT 显性标记；③修正 `modules/question-bank/quiz.html` 错误路径为 `modules/web-app/quiz.html`；④按反馈移除 node_modules 精简发布包（源码保留 package.json，开发者 `npm install` 重建）；⑤开发者资料目录统一归入 `docs/`（原"内部资料"）。
- 版本号由 v4.0 升到 v4.1；发布包文件名 `job-hunting-assistant-v4.1-cross-platform.zip`；文档随版本号同步更新（README/ARCHITECTURE/SHARING-GUIDE/使用说明书）。
- 发布包：单包 59 文件 / 5.8 MB（≤10 MB），SKILL.md 位于 ZIP 根。

## v4.0.1 收尾清理版（2026-08-13）
- 说明书拆分为**两套**：`使用说明书.md`（使用者版）+ `使用说明书-开发者版.md`（开发者版，含架构/扩展/发包/测试/Skill 合规/已知问题）。
- 新增**模板示例画廊**：`modules/web-app/resume-templates.html`（静态）与 Flask `/resume-templates`（`resume_templates.html`），4 套简历模板用相同 CSS + 占位数据真实渲染，供选模板前预览；简历表单与 web-app 均加「👀 查看示例 / ✨ 填入示例并预览」入口。
- 清理源目录：删除已失效的根 `README.md`（仍引用已删除的 docs/、templates/、memory-structure/），清理测试残留 `data/sessions/*` 与 `data/resume_photos/*`，重写 `references/ARCHITECTURE-v4.0.md` 结构图对齐真实目录，修正 `package.json` 失效字段。
- 对照用户自定的 Skill 规范完成**合规性测试**（SKILL.md ≤500 行、description 触发词 8/8、references 一层、自检检查点、示例代替解释、无埋点、无真实密钥），合规 10/10 通过。
- 自动化冒烟 + 合规测试脚本覆盖语法 / Flask 12 模块 / 简历新功能 / web-app JS / 打包完整性，共 55 项全部通过。
- 发布包重建：`cross-platform` 57 文件 / 17.0 MB，`full` 440 文件 / 19.1 MB。

## v4.0.1 合并进步版（2026-08-11）
- 合并两版优点：保留 Flask Web 的「职业规划15题引导式问卷 + 跨模块记忆存档 + 求职力成长体系」，吸收纯前端 `modules/web-app/` 免部署界面。
- 说明书重写为「融合版」：采用清晰的安装步骤叙述，并修正命令为 Windows `py` / macOS·Linux `python3`（此前版本误用裸 `python`，在无 Python PATH 的 Windows 上会找不到）。
- 更新全站文档（README / SKILL.md / docs/*）命令写法，避免 `python` 找不到的坑。
- 文件结构说明补全 `web/`、`modules/web-app/`、`web/store.py`。


## v4.0 (2026-08-10) - 跨平台重构版

### 重大变更
- ✅ **完全解耦平台依赖**：新增「独立 Python 运行模式」（`main.py` + 自配 AI API，零平台依赖，CLI/Web 任选），详见《使用说明书.md》。
- ✅ **Agent 模式改为三层架构**：核心逻辑（触发/流程/模块）完全平台无关；能力抽象层只描述"需要什么能力"；平台适配层放在 `platform-adapters/<平台>.md`。
- ✅ **SKILL.md 不再写死任何平台的工具名**：流程中出现的 `docx`/`pdf`/`xlsx`/`fetch-file-content`/`browser-automation`/`web_fetch`/`cron-job` 统一标注为 OpenClaw 参考实现，要求非 OpenClaw 平台按适配器映射并采用降级方案。
- ✅ **内置 727 道北森离线题库**（`modules/question-bank/quiz.html`，单文件、纯前端、localStorage 存进度）。
- ✅ **内置「生活驱动职业规划」模块**（`modules/career-planning/`）。
- ✅ 统一包内版本号（此前 install.sh / README / SHARING-GUIDE 等散落 v3.0 / 骨架 等表述，现已归一到 v4.0）。

### 已知限制
- 各平台的具体工具映射取决于对应适配器是否填写（OpenClaw 已完整，WorkBuddy / Trea 等需社区补全，见 `platform-adapters/`）。
- 独立 Python 模式需要用户自备 AI API Key。

---

## v0.1 (2026-08-10) - 初始骨架创建

### 新增
- ✅ 创建 SKILL.md 主技能文件
  - 定义触发条件（显式 + 隐式关键词）
  - 定义三大阶段工作流程
  - 定义核心功能模块框架
- ✅ 创建 README.md 开发文档
  - 项目概述和目录结构
  - 推进路径图（4期规划）
  - 技术依赖清单
- ✅ 创建数据结构定义
  - `memory-structure/profile-schema.md` - 个人基本信息结构
  - `memory-structure/progress-schema.md` - 求职进度状态结构
- ✅ 创建模板文件
  - `templates/interview-notes.md` - 面试复盘笔记模板
- ✅ 创建工作流程文档
  - `docs/workflow.md` - 详细工作流程说明

### 待实现（第一期后续工作）
- ⏳ 简历生成模块实现
- ⏳ 岗位分析模块实现
- ⏳ 基础数据持久化逻辑
- ⏳ 与 docx/pdf skill 的集成

### 技术决策
- 采用多用户设计（每个安装者数据独立）
- 第一期面试模拟仅支持文字版，标注语音功能待升级
- 招聘网站信息获取采用 browser-automation 网页抓取方案
- 公司评价搜集采用"指导用户自查 + 结构化整理"方式
- 决策方法默认提供加权评分法 + 决策矩阵，可选 SWOT/决策树/成本效益分析/价值观匹配度

### 已知限制
- 无 ASR 语音识别工具，第一期不支持完整语音面试
- 招聘网站 API 大多不可用，依赖网页抓取（可能不稳定）
- 公司评价平台反爬严格，不直接抓取，仅提供指导

---

## 待更新

下一版本将记录：
- 简历生成功能实现细节
- 岗位分析模块实现细节
- 数据持久化逻辑实现
- Bug 修复和优化记录
