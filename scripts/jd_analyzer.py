#!/usr/bin/env python3
"""
JD 分析工具
分析岗位描述，提取核心要求、关键词，并评估用户匹配度
"""

import json
import os
import re
from pathlib import Path

# 数据落盘目录：默认基于脚本位置推算（跨平台可用）；可用 JOB_HUNTING_HOME 环境变量覆盖
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MEMORY_DIR = Path(os.environ.get("JOB_HUNTING_HOME", str(PROJECT_ROOT))) / "memory" / "job-hunting"
MEMORY_DIR.mkdir(parents=True, exist_ok=True)


class JDAnalyzer:
    """JD 分析器"""
    
    def __init__(self):
        self.common_skills = [
            # 硬技能
            'Python', 'Java', 'JavaScript', 'SQL', 'Excel', 'Photoshop',
            '数据分析', '机器学习', '深度学习', '前端开发', '后端开发',
            # 软技能
            '沟通能力', '团队协作', '逻辑思维', '抗压能力', '学习能力',
            '执行力', '创新能力', '领导力', '时间管理',
            # 运营相关
            '新媒体运营', '内容策划', '用户增长', '活动策划', '社群运营',
            '文案写作', '短视频运营', '公众号运营'
        ]
        
        self.action_verbs = [
            '负责', '主导', '统筹', '协调', '推进', '实施', '优化',
            '设计', '开发', '创建', '改进', '分析', '研究', '评估'
        ]
    
    def analyze_jd(self, jd_text):
        """
        分析岗位 JD
        
        Returns:
            dict: 包含核心要求、关键词、优先级等信息
        """
        result = {
            'hard_skills': [],
            'soft_skills': [],
            'experience_requirements': {},
            'education_requirements': {},
            'keywords': [],
            'priority_ranking': [],
            'responsibilities': [],
            'qualifications': []
        }
        
        # 提取硬技能
        result['hard_skills'] = self._extract_skills(jd_text, skill_type='hard')
        
        # 提取软技能
        result['soft_skills'] = self._extract_skills(jd_text, skill_type='soft')
        
        # 提取经验要求
        result['experience_requirements'] = self._extract_experience(jd_text)
        
        # 提取学历要求
        result['education_requirements'] = self._extract_education(jd_text)
        
        # 提取关键词
        result['keywords'] = self._extract_keywords(jd_text)
        
        # 计算优先级
        result['priority_ranking'] = self._calculate_priority(result)
        
        # 提取职责和要求
        result['responsibilities'] = self._extract_section(jd_text, '职责')
        result['qualifications'] = self._extract_section(jd_text, '要求')
        
        return result
    
    def _extract_skills(self, text, skill_type='hard'):
        """提取技能列表"""
        found_skills = []
        
        for skill in self.common_skills:
            if skill in text:
                if skill_type == 'hard' and skill not in ['沟通能力', '团队协作', '逻辑思维', '抗压能力', '学习能力', '执行力', '创新能力', '领导力', '时间管理']:
                    found_skills.append(skill)
                elif skill_type == 'soft' and skill in ['沟通能力', '团队协作', '逻辑思维', '抗压能力', '学习能力', '执行力', '创新能力', '领导力', '时间管理']:
                    found_skills.append(skill)
        
        return found_skills
    
    def _extract_experience(self, text):
        """提取经验要求"""
        experience = {}
        
        # 工作年限
        year_patterns = [
            r'(\d+)[-\s~至到](\d+)年.*?经验',
            r'(\d+).*?年以上.*?经验',
            r'(\d+)[-~](\d+)年'
        ]
        
        for pattern in year_patterns:
            match = re.search(pattern, text)
            if match:
                if len(match.groups()) == 2:
                    experience['years_min'] = int(match.group(1))
                    experience['years_max'] = int(match.group(2))
                else:
                    experience['years_min'] = int(match.group(1))
                break
        
        # 行业背景
        industry_patterns = [
            r'([互联网|金融|电商|教育|医疗|游戏|社交].*?)行业.*?(?:优先|背景)',
            r'(?:有|具备).{0,10}([互联网|金融|电商|教育|医疗].*?)行业'
        ]
        
        for pattern in industry_patterns:
            match = re.search(pattern, text)
            if match:
                experience['industry'] = match.group(1)
                break
        
        return experience
    
    def _extract_education(self, text):
        """提取学历要求"""
        education = {}
        
        # 学历
        degree_patterns = [
            r'(本科|硕士|博士|大专).*?(?:及以上|以上|学历)',
            r'(?:学历|学位).{0,10}(本科|硕士|博士|大专)'
        ]
        
        for pattern in degree_patterns:
            match = re.search(pattern, text)
            if match:
                education['min_degree'] = match.group(1)
                break
        
        # 专业
        major_match = re.search(r'([计算机|新闻|市场|营销|管理|经济|金融].*?)(?:等)?.{0,5}(?:专业|方向)', text)
        if major_match:
            education['preferred_major'] = major_match.group(1)
        
        return education
    
    def _extract_keywords(self, text):
        """提取关键词"""
        # 简单的高频词提取
        words = re.findall(r'[\u4e00-\u9fa5]{2,6}', text)
        
        # 过滤常见停用词
        stop_words = ['的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这']
        
        # 统计词频
        word_freq = {}
        for word in words:
            if word not in stop_words and len(word) >= 2:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # 返回高频词
        keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:20]
        return [kw[0] for kw in keywords]
    
    def _calculate_priority(self, analysis_result):
        """计算技能优先级"""
        priority = []
        
        # 硬技能权重较高
        for skill in analysis_result['hard_skills']:
            priority.append({
                'skill': skill,
                'weight': 0.3 / len(analysis_result['hard_skills']) if analysis_result['hard_skills'] else 0,
                'type': 'hard'
            })
        
        # 软技能
        for skill in analysis_result['soft_skills']:
            priority.append({
                'skill': skill,
                'weight': 0.15 / len(analysis_result['soft_skills']) if analysis_result['soft_skills'] else 0,
                'type': 'soft'
            })
        
        # 按权重排序
        priority.sort(key=lambda x: x['weight'], reverse=True)
        
        return priority
    
    def _extract_section(self, text, section_keyword):
        """提取特定章节内容"""
        lines = text.split('\n')
        section_content = []
        in_section = False
        
        for line in lines:
            if section_keyword in line and ('##' in line or '**' in line):
                in_section = True
                continue
            
            if in_section:
                if line.startswith('##') or (line.strip() and not line.startswith('-') and not line.startswith('•')):
                    if section_keyword not in line:
                        break
                elif line.strip():
                    section_content.append(line.strip())
        
        return section_content
    
    def calculate_match_score(self, user_profile, jd_analysis):
        """
        计算用户与岗位的匹配度
        
        Args:
            user_profile: 用户档案字典
            jd_analysis: JD 分析结果
        
        Returns:
            float: 匹配度分数 (0-100)
        """
        score = 0
        total_weight = 0
        
        # 检查硬技能匹配
        user_skills = user_profile.get('skills', [])
        for item in jd_analysis['priority_ranking']:
            if item['type'] == 'hard':
                weight = item['weight']
                total_weight += weight
                if item['skill'] in user_skills:
                    score += weight * 100
        
        # 检查软技能匹配
        user_soft_skills = user_profile.get('soft_skills', [])
        for item in jd_analysis['priority_ranking']:
            if item['type'] == 'soft':
                weight = item['weight']
                total_weight += weight
                if item['skill'] in user_soft_skills:
                    score += weight * 100
        
        # 归一化分数
        if total_weight > 0:
            final_score = (score / total_weight) * 100
        else:
            final_score = 0
        
        return min(final_score, 100)
    
    def generate_analysis_report(self, jd_text, output_path=None):
        """
        生成 JD 分析报告
        
        Args:
            jd_text: JD 文本
            output_path: 输出文件路径（可选）
        
        Returns:
            str: 分析报告文本
        """
        analysis = self.analyze_jd(jd_text)
        
        report = f"""# JD 分析报告

## 核心要求

### 硬技能
{chr(10).join(f"- {skill}" for skill in analysis['hard_skills']) if analysis['hard_skills'] else '- 未明确指定'}

### 软技能
{chr(10).join(f"- {skill}" for skill in analysis['soft_skills']) if analysis['soft_skills'] else '- 未明确指定'}

## 经验要求
- **工作年限**: {analysis['experience_requirements'].get('years_min', '未指定')} - {analysis['experience_requirements'].get('years_max', '未指定')} 年
- **行业背景**: {analysis['experience_requirements'].get('industry', '未指定')}

## 学历要求
- **最低学历**: {analysis['education_requirements'].get('min_degree', '未指定')}
- **偏好专业**: {analysis['education_requirements'].get('preferred_major', '未指定')}

## 关键词 TOP 20
{', '.join(analysis['keywords'][:20])}

## 优先级排序
{chr(10).join(f"{i+1}. {item['skill']} (权重: {item['weight']:.2%})" for i, item in enumerate(analysis['priority_ranking'][:10]))}

---

*分析时间: 自动生成*
"""
        
        if output_path:
            Path(output_path).write_text(report, encoding='utf-8')
            print(f"✓ 分析报告已保存: {output_path}")
        
        return report


def main():
    """测试函数"""
    # 读取示例 JD
    jd_path = MEMORY_DIR / "jobs" / "job_001_internet_newmedia.md"
    
    if jd_path.exists():
        jd_text = jd_path.read_text(encoding='utf-8')
        
        analyzer = JDAnalyzer()
        
        # 分析 JD
        print("正在分析 JD...")
        analysis = analyzer.analyze_jd(jd_text)
        
        print(f"\n硬技能: {analysis['hard_skills']}")
        print(f"软技能: {analysis['soft_skills']}")
        print(f"经验要求: {analysis['experience_requirements']}")
        print(f"学历要求: {analysis['education_requirements']}")
        print(f"关键词: {analysis['keywords'][:10]}")
        
        # 生成报告
        report = analyzer.generate_analysis_report(
            jd_text,
            MEMORY_DIR / "jobs" / "job_001_analysis.md"
        )
        
        print("\n✓ JD 分析完成！")
    else:
        print(f"错误: JD 文件不存在 - {jd_path}")


if __name__ == "__main__":
    main()
