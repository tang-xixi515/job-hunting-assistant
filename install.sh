#!/bin/bash
# Job Hunting Assistant Skill - 通用安装脚本（v4.1 跨平台版）
# 用法: bash install.sh
#
# 本脚本只负责"Agent 技能模式"的安装（把本文件夹放进某个 AI 平台的 skills 目录）。
# 如果你只想自己独立运行（不依赖任何平台），请改用"独立 Python 模式"：
#   见根目录《使用说明书.md》—— pip install -r requirements.txt 后 python main.py --mode cli
#
# 支持的平台：检测到 OpenClaw 时自动装入其 skills 目录；其它平台会提示手动放置路径。

set -e

echo "🚀 开始安装 Job Hunting Assistant v4.1（跨平台版）..."

SRC_DIR="$(cd "$(dirname "$0")" && pwd)"

# 1) 尝试自动识别已知平台
TARGET_DIR=""
PLATFORM_NAME=""

if command -v openclaw &> /dev/null; then
    PLATFORM_NAME="OpenClaw"
    TARGET_DIR="$HOME/.openclaw/skills/job-hunting-assistant"
elif [ -d "$HOME/.workbuddy/skills" ]; then
    PLATFORM_NAME="WorkBuddy"
    TARGET_DIR="$HOME/.workbuddy/skills/job-hunting-assistant"
elif [ -d "$HOME/.trea/skills" ]; then
    PLATFORM_NAME="Trea"
    TARGET_DIR="$HOME/.trea/skills/job-hunting-assistant"
fi

if [ -n "$TARGET_DIR" ]; then
    echo "🔍 检测到平台: $PLATFORM_NAME"
    echo "📁 目标目录: $TARGET_DIR"

    if [ -d "$TARGET_DIR" ]; then
        echo "⚠️  检测到已安装的版本"
        printf "是否覆盖？(y/n): "
        read -r confirm
        if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
            echo "取消安装"
            exit 0
        fi
        rm -rf "$TARGET_DIR"
    fi

    mkdir -p "$(dirname "$TARGET_DIR")"
    cp -r "$SRC_DIR" "$TARGET_DIR"
    echo "✅ 已安装到 $TARGET_DIR"
else
    echo "ℹ️  未自动检测到已知平台（OpenClaw / WorkBuddy / Trea）。"
    echo "   请手动把整个文件夹复制到你的 AI 平台的 skills 目录，例如："
    echo "     cp -r \"$SRC_DIR\" <你的平台 skills 目录>/job-hunting-assistant/"
    echo "   然后参考 platform-adapters/<你的平台>.md（没有就按 platform-adapters/README.md 通用原则新建）。"
    echo ""
    echo "💡 或者，不想依赖任何平台？直接用"独立 Python 模式"："
    echo "     见根目录《使用说明书.md》—— pip install -r requirements.txt 后 python main.py --mode cli"
    exit 0
fi

# 仅在 OpenClaw 下尝试安装前端依赖（其它平台不需要）
if [ "$PLATFORM_NAME" = "OpenClaw" ]; then
    echo "📥 正在安装前端依赖（可选）..."
    (cd "$TARGET_DIR" && npm install --production 2>/dev/null) || echo "（跳过 npm 依赖，不影响核心功能）"
fi

echo ""
echo "✅ 安装完成！"
echo ""
echo "📖 使用说明："
echo "   1. 在 $PLATFORM_NAME 中输入以下任一命令触发："
echo "      - 启动求职助手"
echo "      - 帮我改简历"
echo "      - 模拟面试"
echo "      - 比较offer"
echo "      - 不知道选什么工作"
echo ""
echo "   2. 或显式调用："
echo "      <skill>{\"id\":\"job-hunting-assistant\",\"name\":\"job-hunting-assistant\"}</skill>"
echo ""
echo "📚 Agent 模式文档: $TARGET_DIR/SKILL.md"
echo "📚 人类用户手册: $TARGET_DIR/使用说明书.md"
echo ""
