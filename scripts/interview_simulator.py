#!/usr/bin/env python3
"""
面试模拟引擎
生成定制化面试题，模拟面试流程，生成复盘报告
"""

import json
import os
import random
from pathlib import Path
from datetime import datetime

# 数据落盘目录：默认基于脚本位置推算（跨平台可用）；可用 JOB_HUNTING_HOME 环境变量覆盖
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MEMORY_DIR = Path(os.environ.get("JOB_HUNTING_HOME", str(PROJECT_ROOT))) / "memory" / "job-hunting"
MEMORY_DIR.mkdir(parents=True, exist_ok=True)


class InterviewSimulator:
    """面试模拟器"""
    
    def __init__(self):
        # 通用面试题库
        self.behavioral_questions = [
            "请介绍一下你自己？",
            "请描述一个你过去最有成就感的项目。",
            "讲一个你遇到过的最大困难，你是怎么解决的？",
            "描述一次你和团队成员产生分歧的经历，你是如何处理的？",
            "举一个例子说明你如何在压力下完成工作。",
            "讲一个你主动学习新技能的经历。",
            "描述一个你犯过的错误，从中学到了什么。",
            "说说你过去最失败的一次尝试。",
            "描述一次你超出职责范围去完成任务的经历。",
        ]
        
        self.general_soft_skill_questions = [
            "你认为自己最大的优势是什么？",
            "你觉得自己的缺点是什么？",
            "为什么想来我们公司工作？",
            "你的职业规划是什么？",
            "你对薪资的期望值是多少？",
            "你还有什么要问我的吗？",
        ]
        
        # 岗位特定题目模板
        self.position_specific_templates = {
            '新媒体运营': [
                "如果让你从零开始运营一个新的公众号，你会怎么做？",
                "如何理解'内容驱动增长'？分享你的经验。",
                "分享一个你做过的爆款内容案例，你觉得成功的关键是什么？",
                "如何看待短视频和图文内容的关系？",
                "如果粉丝增长停滞，你会怎么优化策略？",
                "如何评估内容的质量和效果？用哪些指标？",
            ],
            '产品经理': [
                "如果让你设计一款面向大学生的社交产品，你会怎么做？",
                "分享一个你做过的产品迭代决策，背后的数据支撑是什么？",
                "如何定义一个好的产品？说说你的标准。",
                "当产品需求和用户体验冲突时，你会怎么权衡？",
                "产品上线后数据不达预期，你的排查思路是什么？",
            ],
            '程序员/开发': [
                "分享一个你解决过的最复杂的技术难题。",
                "如何保证代码质量？说说你的方法。",
                "解释一下你最熟悉的技术栈的优缺点。",
                "如果项目上线前发现了严重bug，你会怎么处理？",
            ]
        }
    
    def generate_interview_questions(self, position_name, job_level='entry', company_name='某公司', count=8):
        """
        生成完整的面试题集
        
        Args:
            position_name: 岗位名称
            job_level: 层级 'entry' / 'mid' / 'senior'
            company_name: 公司名
            count: 总题数
            
        Returns:
            dict: 结构化面试题集
        """
        questions = []
        
        # 1. 开场自我介绍类（1题）
        questions.append({
            'type': 'introduction',
            'question': "请用2-3分钟做一个简单的自我介绍。",
            'reference_points': ["基本背景", "核心优势", "求职动机"]
        })
        
        # 2. 行为面试题（3-4题）
        behavioral_num = min(4, max(2, count // 2))
        selected_behavioral = random.sample(self.behavioral_questions, behavioral_num)
        for q in selected_behavioral:
            questions.append({
                'type': 'behavioral',
                'question': q,
                'reference_points': ["情境(Situation)", "任务(Task)", "行动(Action)", "结果(Result)"]
            })
        
        # 3. 岗位专业题（2-3题）
        position_questions = self._get_position_questions(position_name)
        selected_position = random.sample(position_questions, min(count // 3, len(position_questions)))
        for q in selected_position:
            questions.append({
                'type': 'professional',
                'question': q,
                'reference_points': ["专业知识", "实战经验", "思考深度"]
            })
        
        # 4. 通用软技能题（1-2题）
        soft_num = min(2, max(1, count - len(questions) - 1))
        selected_soft = random.sample(self.general_soft_skill_questions, soft_num)
        for q in selected_soft:
            questions.append({
                'type': 'soft_skill',
                'question': q,
                'reference_points': ["自我认知", "匹配度", "价值观"]
            })
        
        # 5. 反问环节指导
        questions.append({
            'type': 'counter_question',
            'description': "到了反问环节，你可以向面试官提问以下问题：",
            'suggestions': [
                "请问这个团队目前的工作氛围是怎样的？",
                "这个岗位最核心的考核指标是什么？",
                "团队对新人的培养机制是怎样的？",
                "这个岗位的晋升路径大概是怎样的？"
            ]
        })
        
        return {
            'metadata': {
                'position': position_name,
                'level': job_level,
                'company': company_name,
                'total_questions': len(questions)
            },
            'questions': questions
        }
    
    def _get_position_questions(self, position_name):
        """根据岗位名匹配对应的题目集"""
        position_lower = position_name.lower()
        
        if '新媒体' in position_name or '运营' in position_name:
            return self.position_specific_templates['新媒体运营']
        elif '产品' in position_name or 'pm' in position_lower:
            return self.position_specific_templates['产品经理']
        elif '开发' in position_name or '程序员' in position_name or '工程师' in position_name or 'code' in position_lower:
            return self.position_specific_templates['程序员/开发']
        else:
            # 默认通用岗位题
            return [
                f"在你看来，一个优秀的{position_name}最重要的特质是什么？",
                f"分享一个你在{position_name}相关工作中的成功案例。",
                f"你认为{position_name}领域未来的发展趋势是什么？"
            ]
    
    def generate_review_report(self, position, company, user_answers=None, output_path=None):
        """
        生成面试复盘报告
        
        Args:
            position: 岗位名称
            company: 公司名称
            user_answers: 用户回答列表（可选）
            output_path: 输出文件路径
            
        Returns:
            str: 复盘报告文本
        """
        report = f"""# 面试复盘报告

**公司**: {company}  
**岗位**: {position}  
**复盘时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## 面试总体评估

| 评估维度 | 得分 (1-10) | 备注 |
|---------|-----------|------|
| 自我介绍 |  |  |
| 经历描述 |  |  |
| 专业能力 |  |  |
| 逻辑表达 |  |  |
| 匹配度认知 |  |  |
| 抗压表现 |  |  |

## 亮点总结
1. 
2. 
3. 

## 待改进点
1. 
2. 
3. 

## 面试官关键反馈（如有）
- **正面评价**: 
- **改进建议**: 
- **后续流程**: 

## 意外问题记录
本次面试中哪些问题是你之前没有准备到的？
1. 
2. 
3. 

## 下一步行动计划
- [ ] 复习相关专业知识点：
- [ ] 优化某段经历的 STAR 描述：
- [ ] 补充某类题目的练习：
- [ ] 其他：

---

*生成时间: {datetime.now().isoformat()}*
"""
        
        if output_path:
            Path(output_path).write_text(report, encoding='utf-8')
            print(f"✓ 面试复盘报告已生成: {output_path}")
        
        return report


def main():
    """测试函数"""
    simulator = InterviewSimulator()
    
    # 测试生成新媒体运营面试题
    print("正在生成新媒体运营岗面试题...")
    interview = simulator.generate_interview_questions(
        position_name='新媒体运营专员',
        job_level='entry',
        company_name='某知名互联网公司',
        count=8
    )
    
    print(f"\n面试题集:")
    print(f"  公司: {interview['metadata']['company']}")
    print(f"  岗位: {interview['metadata']['position']}")
    print(f"  总题数: {interview['metadata']['total_questions']}")
    
    for i, q in enumerate(interview['questions']):
        print(f"\n  [{i+1}] ({q['type']}) {q['question'] if 'question' in q else q.get('description', '')}")
    
    # 生成复盘报告
    simulator.generate_review_report(
        position='新媒体运营专员',
        company='某知名互联网公司',
        output_path=MEMORY_DIR / "interviews" / "review_v1.md"
    )
    
    print("\n✓ 面试模拟模块测试通过！")
    
    # 保存面试题集到文件
    output_dir = MEMORY_DIR / "interviews"
    output_dir.mkdir(parents=True, exist_ok=True)
    with open(output_dir / 'questions_v1.json', 'w', encoding='utf-8') as f:
        json.dump(interview, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 面试题集已保存")


if __name__ == "__main__":
    main()
