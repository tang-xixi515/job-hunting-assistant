#!/usr/bin/env python3
"""
真实面试复盘引擎 - 引导式复盘系统
通过结构化问题引导用户回顾真实面试经历，生成详细复盘报告
"""

import json
import os
from pathlib import Path
from datetime import datetime

# 数据落盘目录：默认基于脚本位置推算（跨平台可用）；可用 JOB_HUNTING_HOME 环境变量覆盖
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MEMORY_DIR = Path(os.environ.get("JOB_HUNTING_HOME", str(PROJECT_ROOT))) / "memory" / "job-hunting"
MEMORY_DIR.mkdir(parents=True, exist_ok=True)


class InterviewReviewEngine:
    """面试复盘引擎（引导式）"""
    
    def __init__(self):
        # 复盘维度
        self.review_dimensions = {
            'basic_info': {
                'title': '基本信息',
                'questions': [
                    {'key': 'company', 'prompt': '面试的公司名称是？', 'type': 'text'},
                    {'key': 'position', 'prompt': '面试的岗位是？', 'type': 'text'},
                    {'key': 'interview_date', 'prompt': '面试日期（YYYY-MM-DD）？', 'type': 'date'},
                    {'key': 'interview_type', 'prompt': '面试类型？', 'type': 'choice', 
                     'options': ['电话面试', '视频面试', '现场一面', '现场二面', '现场终面', 'HR面']},
                    {'key': 'interviewer_count', 'prompt': '面试官有几位？', 'type': 'number'},
                    {'key': 'duration_minutes', 'prompt': '面试持续了多久（分钟）？', 'type': 'number'}
                ]
            },
            'overall_feeling': {
                'title': '整体感受',
                'questions': [
                    {'key': 'difficulty_level', 'prompt': '整体难度如何？', 'type': 'choice',
                     'options': ['很简单', '比较简单', '适中', '比较难', '非常难']},
                    {'key': 'atmosphere', 'prompt': '面试氛围怎样？', 'type': 'choice',
                     'options': ['很轻松友好', '比较轻松', '中规中矩', '比较紧张', '非常压抑']},
                    {'key': 'self_rating', 'prompt': '你给自己这次表现打几分（1-10分）？', 'type': 'number', 'min': 1, 'max': 10},
                    {'key': 'confidence_change', 'prompt': '面试后你的信心变化？', 'type': 'choice',
                     'options': ['更有信心了', '基本没变', '有点受挫', '很受打击']}
                ]
            },
            'question_review': {
                'title': '题目回顾',
                'questions': [
                    {'key': 'memorable_questions', 'prompt': '印象最深的3个问题是什么？（每行一个）', 'type': 'multiline'},
                    {'key': 'best_answered', 'prompt': '哪道题你回答得最好？为什么？', 'type': 'text'},
                    {'key': 'worst_answered', 'prompt': '哪道题你回答得最不好？当时是怎么说的？', 'type': 'text'},
                    {'key': 'unexpected_questions', 'prompt': '有没有完全没准备到的问题？是什么？', 'type': 'text'},
                    {'key': 'technical_depth', 'prompt': '技术问题挖得深吗？', 'type': 'choice',
                     'options': ['很浅，都是基础', '中等深度', '比较深', '非常深，追问很多层']}
                ]
            },
            'interaction_details': {
                'title': '互动细节',
                'questions': [
                    {'key': 'interviewer_reaction', 'prompt': '面试官对你的回答有什么反应？', 'type': 'choice',
                     'options': ['频频点头认可', '偶尔点头', '面无表情', '皱眉/质疑', '直接打断纠正']},
                    {'key': 'follow_up_questions', 'prompt': '追问多吗？', 'type': 'choice',
                     'options': ['几乎没有追问', '少量追问', '正常追问', '频繁深挖']},
                    {'key': 'your_questions', 'prompt': '反问环节你问了什么？面试官怎么回的？', 'type': 'text'},
                    {'key': 'body_language', 'prompt': '你注意到面试官的肢体语言了吗？（如看表、记笔记等）', 'type': 'text'}
                ]
            },
            'strengths_weaknesses': {
                'title': '优劣势分析',
                'questions': [
                    {'key': 'what_went_well', 'prompt': '你觉得哪些地方做得好？', 'type': 'multiline'},
                    {'key': 'what_went_bad', 'prompt': '哪些地方可以改进？', 'type': 'multiline'},
                    {'key': 'knowledge_gaps', 'prompt': '暴露出哪些知识盲区？', 'type': 'multiline'},
                    {'key': 'communication_issues', 'prompt': '沟通表达上有什么问题？（如啰嗦、逻辑不清等）', 'type': 'text'}
                ]
            },
            'outcome_prediction': {
                'title': '结果预测',
                'questions': [
                    {'key': 'pass_probability', 'prompt': '你觉得自己通过的概率是多少？', 'type': 'choice',
                     'options': ['90%+', '70-90%', '50-70%', '30-50%', '<30%']},
                    {'key': 'offer_signals', 'prompt': '面试官有没有释放任何信号？（如"我们会尽快联系你"、"你对我们感兴趣吗"等）', 'type': 'text'},
                    {'key': 'next_round_hint', 'prompt': '有提到下一轮面试吗？', 'type': 'choice',
                     'options': ['明确说了有下一轮', '暗示可能有', '没说', '明确说没有']},
                    {'key': 'timeline', 'prompt': '大概多久出结果？', 'type': 'text'}
                ]
            },
            'action_items': {
                'title': '行动项',
                'questions': [
                    {'key': 'need_to_learn', 'prompt': '接下来需要补哪些知识点？', 'type': 'multiline'},
                    {'key': 'need_to_practice', 'prompt': '哪些问题需要重新准备更好的回答？', 'type': 'multiline'},
                    {'key': 'resume_adjust', 'prompt': '简历需要调整吗？怎么调？', 'type': 'text'},
                    {'key': 'follow_up_action', 'prompt': '需要发感谢信或跟进邮件吗？内容要点是什么？', 'type': 'text'}
                ]
            }
        }
        
        # 评分标准
        self.scoring_criteria = {
            'technical_skills': '技术能力',
            'communication': '沟通表达',
            'problem_solving': '问题解决',
            'culture_fit': '文化匹配',
            'learning_ability': '学习能力'
        }
    
    def start_review_session(self):
        """启动复盘会话"""
        print("\n" + "="*60)
        print("📝 真实面试复盘系统")
        print("="*60)
        print("\n欢迎使用引导式面试复盘工具！")
        print("我会通过一系列问题，帮你系统地回顾刚才的面试经历。")
        print("请尽量详细、诚实地回答，这样复盘才最有价值。\n")
        
        review_data = {}
        
        # 逐维度收集信息
        for dim_key, dim_config in self.review_dimensions.items():
            print(f"\n{'='*60}")
            print(f"📌 {dim_config['title']}")
            print('='*60)
            
            dim_data = {}
            for q in dim_config['questions']:
                answer = self._ask_question(q)
                if answer is not None:
                    dim_data[q['key']] = answer
            
            review_data[dim_key] = dim_data
        
        return review_data
    
    def _ask_question(self, question_config):
        """提问并获取用户回答"""
        prompt = question_config['prompt']
        qtype = question_config['type']
        
        print(f"\n❓ {prompt}")
        
        if qtype == 'choice':
            options = question_config['options']
            for i, opt in enumerate(options, 1):
                print(f"   {i}. {opt}")
            
            while True:
                try:
                    choice = input("\n请选择（输入数字）: ").strip()
                    idx = int(choice) - 1
                    if 0 <= idx < len(options):
                        return options[idx]
                    else:
                        print(f"请输入1-{len(options)}之间的数字")
                except ValueError:
                    print("请输入有效的数字")
        
        elif qtype == 'number':
            while True:
                try:
                    val = input("请输入: ").strip()
                    num = float(val)
                    min_val = question_config.get('min')
                    max_val = question_config.get('max')
                    if min_val and num < min_val:
                        print(f"最小值是{min_val}")
                        continue
                    if max_val and num > max_val:
                        print(f"最大值是{max_val}")
                        continue
                    return int(num) if num == int(num) else num
                except ValueError:
                    print("请输入有效数字")
        
        elif qtype == 'date':
            while True:
                val = input("请输入（格式：YYYY-MM-DD）: ").strip()
                try:
                    datetime.strptime(val, '%Y-%m-%d')
                    return val
                except ValueError:
                    print("日期格式不正确，请重试")
        
        elif qtype == 'multiline':
            print("（输入完成后，单独一行输入 END 结束）")
            lines = []
            while True:
                line = input()
                if line.strip().upper() == 'END':
                    break
                lines.append(line)
            return '\n'.join(lines) if lines else ''
        
        else:  # text
            return input("请输入: ").strip()
    
    def generate_review_report(self, review_data, output_path=None):
        """生成结构化复盘报告"""
        basic = review_data.get('basic_info', {})
        overall = review_data.get('overall_feeling', {})
        questions = review_data.get('question_review', {})
        interaction = review_data.get('interaction_details', {})
        strengths = review_data.get('strengths_weaknesses', {})
        outcome = review_data.get('outcome_prediction', {})
        actions = review_data.get('action_items', {})
        
        # 构建报告
        report_lines = [
            f"# 面试复盘报告",
            f"",
            f"**面试时间**: {basic.get('interview_date', 'N/A')}",
            f"**公司**: {basic.get('company', 'N/A')}",
            f"**岗位**: {basic.get('position', 'N/A')}",
            f"**面试类型**: {basic.get('interview_type', 'N/A')}",
            f"**面试官人数**: {basic.get('interviewer_count', 'N/A')}位",
            f"**持续时间**: {basic.get('duration_minutes', 'N/A')}分钟",
            f"",
            f"---",
            f"",
            f"## 一、整体评估",
            f"",
            f"| 维度 | 评价 |",
            f"|------|------|",
            f"| 难度等级 | {overall.get('difficulty_level', 'N/A')} |",
            f"| 面试氛围 | {overall.get('atmosphere', 'N/A')} |",
            f"| 自我评分 | {overall.get('self_rating', 'N/A')}/10 |",
            f"| 信心变化 | {overall.get('confidence_change', 'N/A')} |",
            f"",
            f"---",
            f"",
            f"## 二、题目回顾",
            f"",
            f"### 印象最深的问题",
            f"",
        ]
        
        memorable = questions.get('memorable_questions', '')
        if memorable:
            for i, q in enumerate(memorable.split('\n'), 1):
                if q.strip():
                    report_lines.append(f"{i}. {q.strip()}")
        
        report_lines.extend([
            f"",
            f"### 最佳回答",
            f"",
            f"**问题**: {questions.get('best_answered', 'N/A').split('？')[0] if '？' in questions.get('best_answered', '') else 'N/A'}",
            f"",
            f"{questions.get('best_answered', 'N/A')}",
            f"",
            f"### 最差回答",
            f"",
            f"**问题**: {questions.get('worst_answered', 'N/A').split('？')[0] if '？' in questions.get('worst_answered', '') else 'N/A'}",
            f"",
            f"{questions.get('worst_answered', 'N/A')}",
            f"",
            f"### 未准备到的问题",
            f"",
            f"{questions.get('unexpected_questions', '无')}",
            f"",
            f"---",
            f"",
            f"## 三、互动细节",
            f"",
            f"- **面试官反应**: {interaction.get('interviewer_reaction', 'N/A')}",
            f"- **追问频率**: {interaction.get('follow_up_questions', 'N/A')}",
            f"- **技术深度**: {questions.get('technical_depth', 'N/A')}",
            f"- **你的反问**: {interaction.get('your_questions', 'N/A')}",
            f"- **肢体语言观察**: {interaction.get('body_language', '无')}",
            f"",
            f"---",
            f"",
            f"## 四、优劣势分析",
            f"",
            f"### ✅ 做得好的地方",
            f"",
        ])
        
        went_well = strengths.get('what_went_well', '')
        if went_well:
            for item in went_well.split('\n'):
                if item.strip():
                    report_lines.append(f"- {item.strip()}")
        
        report_lines.extend([
            f"",
            f"### ⚠️ 需要改进的地方",
            f"",
        ])
        
        went_bad = strengths.get('what_went_bad', '')
        if went_bad:
            for item in went_bad.split('\n'):
                if item.strip():
                    report_lines.append(f"- {item.strip()}")
        
        report_lines.extend([
            f"",
            f"### 📚 知识盲区",
            f"",
        ])
        
        gaps = strengths.get('knowledge_gaps', '')
        if gaps:
            for item in gaps.split('\n'):
                if item.strip():
                    report_lines.append(f"- {item.strip()}")
        
        report_lines.extend([
            f"",
            f"### 💬 沟通问题",
            f"",
            f"{strengths.get('communication_issues', '无明显问题')}",
            f"",
            f"---",
            f"",
            f"## 五、结果预测",
            f"",
            f"- **通过概率**: {outcome.get('pass_probability', 'N/A')}",
            f"- **面试官信号**: {outcome.get('offer_signals', '无明显信号')}",
            f"- **下一轮提示**: {outcome.get('next_round_hint', 'N/A')}",
            f"- **出结果时间**: {outcome.get('timeline', 'N/A')}",
            f"",
            f"---",
            f"",
            f"## 六、行动项",
            f"",
            f"### 📖 需要补充的知识",
            f"",
        ])
        
        need_learn = actions.get('need_to_learn', '')
        if need_learn:
            for item in need_learn.split('\n'):
                if item.strip():
                    report_lines.append(f"- [ ] {item.strip()}")
        
        report_lines.extend([
            f"",
            f"### 🎯 需要重新准备的问题",
            f"",
        ])
        
        need_practice = actions.get('need_to_practice', '')
        if need_practice:
            for item in need_practice.split('\n'):
                if item.strip():
                    report_lines.append(f"- [ ] {item.strip()}")
        
        report_lines.extend([
            f"",
            f"### 📝 简历调整建议",
            f"",
            f"{actions.get('resume_adjust', '无需调整')}",
            f"",
            f"### ✉️ 跟进动作",
            f"",
            f"{actions.get('follow_up_action', '暂无')}",
            f"",
            f"---",
            f"",
            f"*复盘时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}*",
            f"*下次面试前，请回顾本报告中的\"行动项\"部分*"
        ])
        
        full_report = '\n'.join(report_lines)
        
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            Path(output_path).write_text(full_report, encoding='utf-8')
            print(f"\n✓ 复盘报告已保存: {output_path}")
        
        return full_report
    
    def save_review_json(self, review_data, output_path=None):
        """保存结构化JSON数据（供后续分析）"""
        json_data = {
            'metadata': {
                'review_time': datetime.now().isoformat(),
                'version': '1.0'
            },
            'data': review_data
        }
        
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            Path(output_path).write_text(json.dumps(json_data, ensure_ascii=False, indent=2), encoding='utf-8')
            print(f"✓ JSON数据已保存: {output_path}")
        
        return json_data


def main():
    """主函数"""
    engine = InterviewReviewEngine()
    
    # 启动复盘会话
    review_data = engine.start_review_session()
    
    # 生成报告
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    company = review_data.get('basic_info', {}).get('company', 'unknown').replace('/', '_')
    position = review_data.get('basic_info', {}).get('position', 'unknown').replace('/', '_')
    
    output_dir = MEMORY_DIR / "interview-reviews"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    md_path = output_dir / f"review_{company}_{position}_{timestamp}.md"
    json_path = output_dir / f"review_{company}_{position}_{timestamp}.json"
    
    print("\n" + "="*60)
    print("正在生成复盘报告...")
    print("="*60)
    
    report = engine.generate_review_report(review_data, str(md_path))
    engine.save_review_json(review_data, str(json_path))
    
    print("\n" + "="*60)
    print("✅ 复盘完成！")
    print("="*60)
    print(f"\n📄 Markdown报告: {md_path}")
    print(f"📊 JSON数据: {json_path}")
    print("\n💡 建议:")
    print("   1. 仔细阅读报告中的\"行动项\"部分")
    print("   2. 下次面试前回顾本次复盘")
    print("   3. 定期汇总多个复盘报告，找出共性弱点")


if __name__ == "__main__":
    main()
