# 求职助手 · job-hunting-assistant (v4.1)

一个覆盖求职全流程的 WorkBuddy 技能（Skill）：职业规划、简历生成与优化、JD 分析、面试模拟与复盘、题库刷题、Offer 比较与决策、求职画像、面试记录等。

> 当前版本：**v4.1（2026-08-20 · 产品反馈修订版）【当前最新版本】**
> 上一版 v4.0（2026-08-10 · 跨平台重构版）已归档于版本历史。

## 目录结构

- `SKILL.md` — 技能入口与说明（必读）
- `modules/` `core/` `providers/` `platform-adapters/` — 功能模块与适配层
- `web/` — 纯前端 web-app（含 `quiz.html` 刷题页等）
- `references/` — 架构（`ARCHITECTURE-v4.1.md`）、分享指引、更新日志（`changelog.md`）
- `使用说明书.md` / `使用说明书-开发者版.md` — 普通用户与开发者文档
- `README-v4.1.md` — 详细版本说明
- `release/` — **预构建交付包**：`job-hunting-assistant-v4.1-cross-platform.zip`（单包，约 5.8MB / 59 文件，跨平台，不含 node_modules，开发者自行 `npm install`）

## 安装方式

方式一（推荐，用交付包）：
1. 解压 `release/job-hunting-assistant-v4.1-cross-platform.zip`
2. 将解压出的目录放入 `~/.workbuddy/skills/`（Windows 通常为 `C:\Users\<用户名>\.workbuddy\skills\`）

方式二（用源码 + 安装脚本）：
```bash
# 进入本仓库根目录
bash install.sh        # 自动链接/复制到 ~/.workbuddy/skills/
# 若 web-app 需要本地运行依赖：
cd web && npm install
```

## 发布说明（v4.1 相对 v4.0 的修订）

- 模块编号统一（消除模块0/0.5 残留）
- 自检步骤增加 CHECKPOINT 显性标记
- `quiz.html` 路径由 `question-bank/` 改为 `web-app/`
- `docs/` 目录改名整合、明确排除 `node_modules` 以减小体积
- 版本号全面对齐至 v4.1

详见 `release/交付说明.md` 与 `release/测试报告.md`。
