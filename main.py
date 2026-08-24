#!/usr/bin/env python3
"""
Job Hunting Assistant - 主入口
支持多种运行模式：CLI / Web / Platform Adapter
"""

import sys
import argparse
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def main():
    parser = argparse.ArgumentParser(description='Job Hunting Assistant v4.1')
    parser.add_argument(
        '--mode', 
        choices=['cli', 'web', 'adapter'],
        default='cli',
        help='运行模式: cli(命令行) / web(Web界面) / adapter(平台适配器)'
    )
    parser.add_argument(
        '--config',
        default='config/ai_providers.yaml',
        help='配置文件路径'
    )
    
    args = parser.parse_args()

    # Web 模式独立启动：不要求先配置 API Key，未配置时进入演示模式
    if args.mode == 'web':
        run_web_mode(args.config)
        return

    # CLI / Adapter 模式：需要有效配置
    from core.config_manager import ConfigManager
    try:
        config = ConfigManager(args.config)
    except FileNotFoundError as e:
        print(f"\n❌ {e}")
        sys.exit(1)

    if not config.validate():
        print("\n❌ 配置验证失败，请检查配置文件；")
        print("   或先运行 `python main.py --mode web` 在网页「配置」页里填写 API Key。")
        sys.exit(1)

    print(f"✅ 配置加载成功，使用提供商: {config.get_ai_config()['provider']}")

    # 根据模式启动
    if args.mode == 'cli':
        run_cli_mode(config)
    elif args.mode == 'adapter':
        run_adapter_mode(config)


def run_cli_mode(config):
    """命令行交互模式"""
    print("\n" + "="*60)
    print("🎯 Job Hunting Assistant v4.1 - 命令行模式")
    print("="*60)
    print("\n可用功能:")
    print("  1. 职业规划")
    print("  2. 简历生成")
    print("  3. JD分析")
    print("  4. 面试模拟")
    print("  5. 面试复盘")
    print("  6. Offer比较")
    print("  7. 退出")
    
    while True:
        try:
            choice = input("\n请选择功能 (1-7): ").strip()
            
            if choice == '7':
                print("再见！祝你求职顺利！✨")
                break
            elif choice == '1':
                run_career_planning(config)
            elif choice == '2':
                run_resume_generation(config)
            elif choice == '3':
                run_jd_analysis(config)
            elif choice == '4':
                run_interview_simulation(config)
            elif choice == '5':
                run_interview_review(config)
            elif choice == '6':
                run_offer_comparison(config)
            else:
                print("无效选择，请重试")
        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"❌ 错误: {e}")


def run_career_planning(config):
    """职业规划"""
    print("\n🧭 启动职业规划模块...")
    # TODO: 调用career-planning模块


def run_resume_generation(config):
    """简历生成"""
    print("\n📄 启动简历生成模块...")
    # TODO: 调用resume_generator


def run_jd_analysis(config):
    """JD分析"""
    print("\n🔍 启动JD分析模块...")
    # TODO: 调用jd_analyzer


def run_interview_simulation(config):
    """面试模拟"""
    print("\n🎤 启动面试模拟模块...")
    # TODO: 调用interview_simulator


def run_interview_review(config):
    """面试复盘"""
    print("\n📝 启动面试复盘模块...")
    from scripts.interview_review_engine import InterviewReviewEngine
    
    engine = InterviewReviewEngine()
    review_data = engine.start_review_session()
    
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    company = review_data.get('basic_info', {}).get('company', 'unknown')
    position = review_data.get('basic_info', {}).get('position', 'unknown')
    
    output_dir = Path('data/interview-reviews')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    md_path = output_dir / f"review_{company}_{position}_{timestamp}.md"
    json_path = output_dir / f"review_{company}_{position}_{timestamp}.json"
    
    report = engine.generate_review_report(review_data, str(md_path))
    engine.save_review_json(review_data, str(json_path))
    
    print(f"\n✅ 复盘完成！报告已保存至: {md_path}")


def run_offer_comparison(config):
    """Offer比较"""
    print("\n⚖️ 启动Offer比较模块...")
    # TODO: 调用offer_comparator


def run_web_mode(config_path='config/ai_providers.yaml'):
    """Web界面模式（不要求先配置 API Key，缺失则进入演示模式）"""
    print("\n🌐 启动Web界面...")
    try:
        from web.app import create_app
        app = create_app(config=None)  # 内部自动解析/降级配置
        print("✅ 已在 http://localhost:8080 启动（未配置 AI 时为演示模式）")
        print("   按 Ctrl+C 停止")
        app.run(host='0.0.0.0', port=8080, debug=False)
    except ImportError:
        print("❌ Web 依赖未安装，请运行: pip install flask jinja2")


def run_adapter_mode(config):
    """平台适配器模式"""
    print("\n🔌 启动平台适配器模式...")
    # TODO: 根据环境变量或配置选择适配器
    print("请使用对应的平台插件调用此Skill")


if __name__ == "__main__":
    main()
