# 📤 Job Hunting Assistant - 分享指南

**版本**: v4.1（跨平台版）  
**最后更新**: 2026-08-20

---

## 🎯 这个包怎么用？（先读这句）

本包有 **两种用法**，接收方按需选一种即可，不要被"装到 OpenClaw"的旧说法限制：

1. **Agent 技能模式**（你有支持 skill 的 AI 平台，如 OpenClaw / WorkBuddy / Trea）
   把解压后的文件夹放进该平台的 `skills/` 目录，平台的 AI 会读取 `SKILL.md` 来帮你。具体工具映射看 `platform-adapters/<平台>.md`。
2. **独立 Python 模式**（你只是想自己跑，不依赖任何平台）⭐ 最省事
   只要装了 Python 3.8+：`py -m pip install -r requirements.txt` → 在 `config/ai_providers.yaml` 填自己的 AI API Key → `py main.py --mode cli`（或 `--mode web`）。详见根目录《使用说明书.md》。**这个模式零平台依赖，任何拿到 zip 的人都能用。**

---

## 🎯 快速开始

根据你的需求选择合适的分享方式：

| 方式 | 适合场景 | 难度 | 推荐指数 |
|------|---------|------|---------|
| **直接复制文件夹** | 分享给朋友/同事 | ⭐ | ⭐⭐⭐⭐⭐ |
| **ClawHub发布** | 公开给所有人，支持自动更新 | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **GitHub仓库** | 开源协作，版本管理 | ⭐⭐ | ⭐⭐⭐⭐ |
| **一键安装脚本** | 批量部署，自动化安装 | ⭐⭐ | ⭐⭐⭐ |

---

## 方式1: 直接复制文件夹（最简单）⭐ 推荐

### 适用场景
- 分享给身边的朋友、同事
- 小范围使用
- 不需要版本管理

### 操作步骤

**发送方**：
```bash
# 1. 在包根目录执行，打包整个文件夹（注意：从包外层打包，保持目录名）
zip -r job-hunting-assistant.zip job-hunting-assistant/

# 2. 发送zip文件给对方
# 通过微信/邮件/网盘等方式
```

**接收方（任选一种用法）**：

- **想用独立 Python 模式（推荐，零依赖）**：直接解压，按《使用说明书.md》三步跑起来。
- **想用 Agent 技能模式**：把解压后的文件夹放进你平台的 `skills/` 目录，例如：
  ```bash
  # OpenClaw
  unzip job-hunting-assistant.zip -d ~/.openclaw/skills/
  # WorkBuddy
  unzip job-hunting-assistant.zip -d ~/.workbuddy/skills/
  # 其它平台请参考 platform-adapters/README.md
  ```
  验证：
  ```bash
  ls <你的平台 skills 目录>/job-hunting-assistant/SKILL.md
  ```
  也欢迎直接运行 `bash install.sh`，脚本会自动识别已知平台或给出手动指引。

### 包含内容
- ✅ 所有Python/JS脚本（7个）
- ✅ 完整文档体系（12+个Markdown）
- ✅ 平台适配文件（4个）
- ✅ .learnings/经验记录
- ✅ package.json依赖配置

---

## 方式2: ClawHub发布（最专业）🌟

### 适用场景
- 希望全球用户都能安装
- 需要自动更新机制
- 想要建立个人品牌

### 前置条件
- 注册ClawHub账号: https://clawhub.ai
- 安装ClawHub CLI: `npm install -g @clawhub/cli`

### 发布步骤

```bash
# 1. 登录ClawHub
clawhub login

# 2. 进入Skill目录
cd /root/.openclaw/workspace/skills/job-hunting-assistant

# 3. 检查.clawhub配置
cat .clawhub/origin.json
# 应该包含:
# {
#   "name": "job-hunting-assistant",
#   "version": "3.0.0",
#   "description": "求职助手Skill，覆盖职业规划、简历生成、面试模拟、Offer比较全流程"
# }

# 4. 发布
clawhub publish

# 5. 验证发布
clawhub search job-hunting-assistant
```

### 其他人安装
```bash
# 一行命令安装
clawhub install job-hunting-assistant

# 或指定版本
clawhub install job-hunting-assistant@3.0.0
```

### 更新维护
```bash
# 修改代码后更新版本
# 1. 修改 .clawhub/origin.json 中的 version
# 2. 再次发布
clawhub publish

# 用户端更新
clawhub update job-hunting-assistant
```

---

## 方式3: GitHub仓库分享 💻

### 适用场景
- 开源项目，欢迎贡献
- 需要Issue跟踪和PR协作
- 希望有完整的版本历史

### 创建仓库

```bash
# 1. 初始化Git
cd /root/.openclaw/workspace/skills/job-hunting-assistant
git init
git add .
git commit -m "Initial commit: Job Hunting Assistant v3.0"

# 2. 在GitHub创建新仓库
# 访问 https://github.com/new
# 仓库名: job-hunting-assistant
# 描述: 一站式求职超级助手，覆盖职业规划→简历→面试→Offer决策全流程

# 3. 关联远程仓库
git remote add origin https://github.com/你的用户名/job-hunting-assistant.git
git branch -M main
git push -u origin main
```

### 添加README.md（如果还没有）
```bash
# 创建友好的README
cat > README.md << 'EOF'
# Job Hunting Assistant 🎯

一站式求职超级助手，覆盖从「不知道做什么」到「拿到offer选哪个」的全流程。

## ✨ 功能特性

- 🧭 **生活驱动职业规划** - 15题引导式对话，找到真正适合的职业方向
- 📝 **智能简历生成** - 双模式输入，3种格式输出(txt/docx/pdf)
- 🔍 **JD智能分析** - 自动提取核心要求、关键词、优先级
- 🎤 **交互式面试模拟** - 逐轮问答，AI实时评估打分反馈
- ⚖️ **Offer科学比较** - 4种决策方法综合分析

## 🚀 安装

### 方式1: ClawHub
```bash
clawhub install job-hunting-assistant
```

### 方式2: 手动安装
```bash
git clone https://github.com/你的用户名/job-hunting-assistant.git
cp -r job-hunting-assistant ~/.openclaw/skills/
```

## 📖 使用

在OpenClaw中输入任一命令触发：
- "启动求职助手"
- "帮我改简历"
- "模拟面试"
- "比较offer"
- "不知道选什么工作"

## 📄 许可证

MIT License
EOF

git add README.md
git commit -m "Add README"
git push
```

### 其他人使用
```bash
# 克隆并安装
git clone https://github.com/你的用户名/job-hunting-assistant.git
cp -r job-hunting-assistant ~/.openclaw/skills/
```

---

## 方式4: 一键安装脚本 🚀

### 适用场景
- 批量部署到多台机器
- 非技术人员也能轻松安装
- 企业内部推广

### 使用方法

我已经为你创建了 `install.sh` 脚本，位于：
```
/root/.openclaw/workspace/skills/job-hunting-assistant/install.sh
```

**发送方**：
```bash
# 打包整个Skill（包含install.sh）
cd /root/.openclaw/workspace/skills/
tar -czf job-hunting-assistant.tar.gz job-hunting-assistant/

# 发送给对方
```

**接收方**：
```bash
# 1. 解压
tar -xzf job-hunting-assistant.tar.gz

# 2. 运行安装脚本
cd job-hunting-assistant
bash install.sh

# 3. 完成！
```

### 脚本功能
- ✅ 自动检测OpenClaw是否安装
- ✅ 检查是否已存在旧版本
- ✅ 自动复制文件到正确位置
- ✅ 自动安装npm依赖
- ✅ 显示使用说明

---

## 📊 各方式对比

| 特性 | 直接复制 | ClawHub | GitHub | 安装脚本 |
|------|---------|---------|--------|---------|
| **安装难度** | 低 | 极低 | 中 | 极低 |
| **更新便利性** | ❌ 手动 | ✅ 自动 | ⚠️ Git pull | ❌ 手动 |
| **版本管理** | ❌ | ✅ | ✅ | ❌ |
| **可见范围** | 私有 | 公开/私有 | 公开/私有 | 私有 |
| **适合人群** | 朋友间分享 | 全球用户 | 开发者 | 企业/团队 |
| **维护成本** | 高 | 低 | 中 | 高 |

---

## 💡 最佳实践建议

### 个人使用
→ **方式1（直接复制）** 或 **方式4（安装脚本）**

### 开源项目
→ **方式3（GitHub）** + README文档 + MIT许可证

### 商业化产品
→ **方式2（ClawHub）** + 版本管理 + 付费墙（可选）

### 企业内部推广
→ **方式4（安装脚本）** + 内部Wiki文档

---

## 🎁 Bonus: 制作演示视频

如果你想更生动地展示这个Skill，可以录制一个3-5分钟的演示视频：

**推荐内容结构**：
1. 开场（30秒）- 介绍Skill能解决什么问题
2. 职业规划演示（1分钟）- 展示15题对话流程
3. 简历生成演示（1分钟）- 从口语化描述到3种格式输出
4. 面试模拟演示（1分钟）- 展示逐轮问答+AI评估
5. Offer比较演示（30秒）- 展示4种决策方法
6. 结尾（30秒）- 如何安装和使用

**工具推荐**：
- OBS Studio（免费开源）
- Loom（在线录制）
- CapCut（后期剪辑）

---

## ❓ 常见问题

**Q: 对方没有OpenClaw怎么办？**  
A: 需要先安装OpenClaw，参考官方文档: https://docs.openclaw.ai

**Q: Skill太大，传输慢怎么办？**  
A: 可以删除 `node_modules/` 目录后再打包（对方安装时会自动重新下载依赖）

**Q: 如何限制只有特定人能使用？**  
A: 
- 方式1: 私下分享，不公开发布
- 方式2: ClawHub设置私有仓库
- 方式3: GitHub设置私有仓库

**Q: 如何统计有多少人安装了？**  
A: 
- ClawHub: 后台查看安装数据
- GitHub: 查看Star/Fork数量
- 其他方式: 需要自己埋点统计

---

## 📞 需要帮助？

如果在分享过程中遇到问题，可以：
1. 查看 `.learnings/ERRORS.md` 排查常见错误
2. 查阅官方文档: https://docs.openclaw.ai
3. 加入OpenClaw社区: https://discord.com/invite/clawd

---

**祝你分享顺利！** 🎉
