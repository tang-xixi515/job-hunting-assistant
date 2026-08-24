#!/usr/bin/env python3
"""
Offer 比较与决策辅助引擎
支持加权评分法、决策矩阵、SWOT 分析等多种决策方法
"""

import json
import os
from pathlib import Path
from datetime import datetime

# 数据落盘目录：默认基于脚本位置推算（跨平台可用）；可用 JOB_HUNTING_HOME 环境变量覆盖
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MEMORY_DIR = Path(os.environ.get("JOB_HUNTING_HOME", str(PROJECT_ROOT))) / "memory" / "job-hunting"
MEMORY_DIR.mkdir(parents=True, exist_ok=True)


class OfferComparator:
    """Offer 比较器"""
    
    def __init__(self):
        # 默认比较维度（10个核心维度）
        self.default_dimensions = [
            {
                'id': 'salary',
                'name': '薪资待遇',
                'description': '基本工资、奖金、期权、年终奖等',
                'default_weight': 25
            },
            {
                'id': 'location',
                'name': '工作地点',
                'description': '通勤时间、生活成本、城市偏好',
                'default_weight': 10
            },
            {
                'id': 'career_growth',
                'name': '发展前景',
                'description': '晋升空间、学习机会、行业前景',
                'default_weight': 20
            },
            {
                'id': 'culture',
                'name': '公司文化',
                'description': '工作氛围、价值观匹配、团队规模',
                'default_weight': 10
            },
            {
                'id': 'work_life_balance',
                'name': '工作强度',
                'description': '加班情况、休假制度、工作生活平衡',
                'default_weight': 10
            },
            {
                'id': 'benefits',
                'name': '福利待遇',
                'description': '五险一金、补充保险、其他福利',
                'default_weight': 5
            },
            {
                'id': 'stability',
                'name': '公司稳定性',
                'description': '规模、融资情况、行业地位、抗风险能力',
                'default_weight': 10
            },
            {
                'id': 'skill_growth',
                'name': '个人成长',
                'description': '技能提升、人脉积累、简历加分',
                'default_weight': 10
            }
        ]
    
    def add_offer(self, offer_data, offers_list):
        """
        添加一个 Offer
        
        Args:
            offer_data: Offer 信息字典
            offers_list: 现有 Offer 列表
            
        Returns:
            list: 更新后的列表
        """
        offer_data['added_time'] = datetime.now().isoformat()
        offers_list.append(offer_data)
        return offers_list
    
    def calculate_weighted_score(self, offer, dimension_weights):
        """
        计算加权总分
        
        Args:
            offer: Offer 数据（包含各维度 1-10 分）
            dimension_weights: 各维度权重字典
            
        Returns:
            float: 加权总分（0-100）
        """
        total_score = 0
        total_weight = 0
        
        for dim_id, weight in dimension_weights.items():
            if dim_id in offer.get('scores', {}):
                score = offer['scores'][dim_id]
                total_score += score * (weight / 10)  # 1-10 分 × 权重%
                total_weight += weight
        
        # 归一化
        if total_weight > 0:
            final_score = (total_score / total_weight) * 100
        else:
            final_score = 0
        
        return round(final_score, 2)
    
    def generate_decision_matrix(self, offers, dimension_weights=None):
        """
        生成决策矩阵
        
        Args:
            offers: Offer 列表
            dimension_weights: 维度权重（可选，使用默认权重）
            
        Returns:
            dict: 结构化决策矩阵
        """
        # 使用默认权重如果未提供
        if not dimension_weights:
            dimension_weights = {dim['id']: dim['default_weight'] for dim in self.default_dimensions}
        
        # 计算加权分
        matrix = {
            'dimensions': self.default_dimensions,
            'dimension_weights': dimension_weights,
            'offers': [],
            'ranking': []
        }
        
        for offer in offers:
            total_score = self.calculate_weighted_score(offer, dimension_weights)
            matrix['offers'].append({
                'name': offer.get('company', '未知公司'),
                'position': offer.get('position', '未知岗位'),
                'scores': offer.get('scores', {}),
                'total_score': total_score,
                'raw_data': offer
            })
        
        # 排序
        matrix['ranking'] = sorted(matrix['offers'], key=lambda x: x['total_score'], reverse=True)
        
        return matrix
    
    def generate_swot_analysis(self, offer):
        """
        为单个 Offer 生成 SWOT 分析
        
        Args:
            offer: Offer 数据
            
        Returns:
            dict: SWOT 分析结果
        """
        return {
            'strengths': offer.get('swot_strengths', [
                '薪资待遇较好',
                '平台大，简历加分',
                '团队技术氛围好'
            ]),
            'weaknesses': offer.get('swot_weaknesses', [
                '加班较多',
                '通勤时间长',
                '晋升路径不清晰'
            ]),
            'opportunities': offer.get('swot_opportunities', [
                '行业处于上升期',
                '有机会接触核心业务',
                '可以积累头部公司经验'
            ]),
            'threats': offer.get('swot_threats', [
                '行业竞争激烈，裁员风险',
                '该岗位人员流动大',
                '技术迭代快，持续学习压力大'
            ])
        }
    
    def generate_comparison_markdown(self, offers, output_path=None):
        """
        生成 Markdown 格式的 Offer 对比报告
        
        Args:
            offers: Offer 列表
            output_path: 输出文件路径（可选）
            
        Returns:
            str: Markdown 报告
        """
        # 使用默认权重生成决策矩阵
        matrix = self.generate_decision_matrix(offers)
        
        # 构建报告
        report_lines = [
            "# Offer 对比分析报告\n",
            f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n",
            "## 一、加权评分排名\n",
            "| 排名 | 公司 | 岗位 | 加权总分 | 等级 |",
            "|------|------|------|---------|------|"
        ]
        
        # 添加排名表
        for i, item in enumerate(matrix['ranking']):
            score = item['total_score']
            level = "S级 ✨" if score >= 90 else "A级 ⭐" if score >= 80 else "B级" if score >= 70 else "C级"
            report_lines.append(f"| {i+1} | {item['name']} | {item['position']} | {score} | {level} |")
        
        # 维度权重说明
        report_lines.extend([
            "\n## 二、维度权重说明\n",
            "| 维度 | 权重 | 说明 |",
            "|------|------|------|"
        ])
        for dim in self.default_dimensions:
            w = matrix['dimension_weights'].get(dim['id'], dim['default_weight'])
            report_lines.append(f"| {dim['name']} | {w}% | {dim['description']} |")
        
        # 各 Offer 详情表
        report_lines.append("\n## 三、详细对比表\n")
        dim_names = [d['name'] for d in self.default_dimensions]
        header = "| Offer | " + " | ".join(dim_names) + " | 总分 |"
        separator = "|------|" + "|".join(["------" for _ in dim_names]) + "|------|"
        report_lines.extend([header, separator])
        
        for item in matrix['offers']:
            scores = []
            for dim in self.default_dimensions:
                s = item['scores'].get(dim['id'], '-')
                scores.append(str(s))
            line = f"| **{item['name']}** | " + " | ".join(scores) + f" | **{item['total_score']}** |"
            report_lines.append(line)
        
        # 第一名 SWOT 分析
        if len(matrix['ranking']) > 0:
            top_offer = matrix['ranking'][0]['raw_data']
            swot = self.generate_swot_analysis(top_offer)
            
            report_lines.extend([
                f"\n## 四、最高分 Offer SWOT 深度分析: {top_offer.get('company', '')}\n",
                "### ✅ 优势 (Strengths)",
                "\n".join([f"- {s}" for s in swot['strengths']]),
                "\n### ⚠️ 劣势 (Weaknesses)",
                "\n".join([f"- {s}" for s in swot['weaknesses']]),
                "\n### 🚀 机会 (Opportunities)",
                "\n".join([f"- {o}" for o in swot['opportunities']]),
                "\n### 🛡️ 威胁 (Threats)",
                "\n".join([f"- {t}" for t in swot['threats']]),
            ])
        
        # 分析结论
        report_lines.extend([
            "\n## 五、AI 建议参考\n",
            "- **得分最高**: ",
            f"  - 推荐优先考虑 **{matrix['ranking'][0]['name']}**，综合加权分为 {matrix['ranking'][0]['total_score']} 分",
            "- **决策提醒**: ",
            "  - 建议结合你自己的核心价值观判断最终结果",
            "  - 薪资权重可以根据你的实际情况调整",
            "  - 如果有不确定的维度，建议多调研多咨询前辈",
            "\n---\n",
            "*本报告仅供参考，最终决策由你自己做出*"
        ])
        
        full_report = '\n'.join(report_lines)
        
        if output_path:
            Path(output_path).write_text(full_report, encoding='utf-8')
            print(f"✓ Offer 对比报告已生成: {output_path}")
        
        return full_report
    
    def generate_xlsx_data(self, offers):
        """
        生成可用于 xlsx skill 的结构化数据
        
        Returns:
            dict: xlsx 兼容数据结构
        """
        matrix = self.generate_decision_matrix(offers)
        
        headers = ['公司', '岗位'] + [d['name'] for d in self.default_dimensions] + ['加权总分']
        rows = []
        
        for item in matrix['offers']:
            row = [item['name'], item['position']]
            for dim in self.default_dimensions:
                row.append(item['scores'].get(dim['id'], '-'))
            row.append(item['total_score'])
            rows.append(row)
        
        return {
            'sheet_name': 'Offer 对比',
            'headers': headers,
            'rows': rows
        }
    
    def generate_decision_tree(self, offers):
        """
        生成决策树分析
        
        Args:
            offers: Offer 列表
            
        Returns:
            dict: 决策树结果
        """
        tree = {
            'title': 'Offer 决策树分析',
            'conditions': [
                {'id': 'location', 'name': '地点满意度', 'threshold': 6},
                {'id': 'salary', 'name': '薪资达标', 'threshold': 7},
                {'id': 'career_growth', 'name': '成长空间足够', 'threshold': 7},
                {'id': 'stability', 'name': '公司稳定性', 'threshold': 6}
            ],
            'leaves': []
        }
        
        for offer in offers:
            path = []
            score = 0
            scores = offer.get('scores', {})
            
            # 条件1：地点
            loc_ok = scores.get('location', 5) >= 6
            path.append({'condition': '地点满意度', 'answer': '是' if loc_ok else '否', 'pass': loc_ok})
            if loc_ok:
                score += 25
            
            # 条件2：薪资
            sal_ok = scores.get('salary', 5) >= 7
            path.append({'condition': '薪资达标', 'answer': '是' if sal_ok else '否', 'pass': sal_ok})
            if sal_ok:
                score += 25
            
            # 条件3：成长
            grow_ok = scores.get('career_growth', 5) >= 7
            path.append({'condition': '成长空间', 'answer': '是' if grow_ok else '否', 'pass': grow_ok})
            if grow_ok:
                score += 25
            
            # 条件4：稳定
            stab_ok = scores.get('stability', 5) >= 6
            path.append({'condition': '公司稳定性', 'answer': '是' if stab_ok else '否', 'pass': stab_ok})
            if stab_ok:
                score += 25
            
            tree['leaves'].append({
                'offer_name': offer.get('company'),
                'path': path,
                'total_score': score
            })
        
        tree['leaves'].sort(key=lambda x: x['total_score'], reverse=True)
        return tree
    
    def cost_benefit_analysis(self, offers):
        """
        成本效益分析
        
        Args:
            offers: Offer 列表
            
        Returns:
            dict: 成本效益分析结果
        """
        analysis = {
            'detail': []
        }
        
        for offer in offers:
            name = offer.get('company')
            scores = offer.get('scores', {})
            
            # 长期收益（3年预期）
            long_term = (
                scores.get('salary', 5) * 0.2 +
                scores.get('career_growth', 5) * 0.3 +
                scores.get('skill_growth', 5) * 0.3 +
                scores.get('stability', 5) * 0.2
            ) * 10
            
            # 短期成本
            short_cost = (
                (10 - scores.get('location', 5)) * 0.2 +
                (10 - scores.get('work_life_balance', 5)) * 0.25 +
                (10 - scores.get('culture', 5)) * 0.25 +
                (10 - scores.get('benefits', 5)) * 0.3
            ) * 10
            
            net_value = long_term - short_cost
            
            analysis['detail'].append({
                'company': name,
                'long_term_benefit': round(long_term, 2),
                'short_term_cost': round(short_cost, 2),
                'net_value': round(net_value, 2),
                'roi_level': '高' if net_value >= 60 else '中' if net_value >= 40 else '低'
            })
        
        analysis['detail'].sort(key=lambda x: x['net_value'], reverse=True)
        return analysis
    
    def values_match_analysis(self, offers, user_values=None):
        """
        价值观匹配度评估
        
        Args:
            offers: Offer 列表
            user_values: 用户核心价值观权重（可选）
            
        Returns:
            dict: 价值观匹配度分析
        """
        if not user_values:
            user_values = {
                'growth': 0.3,      # 成长性
                'balance': 0.25,    # 工作生活平衡
                'money': 0.25,      # 经济回报
                'impact': 0.2       # 社会影响力
            }
        
        results = []
        for offer in offers:
            scores = offer.get('scores', {})
            
            # 映射到价值观维度
            growth_score = (scores.get('career_growth', 5) + scores.get('skill_growth', 5)) / 2
            balance_score = scores.get('work_life_balance', 5)
            money_score = (scores.get('salary', 5) + scores.get('benefits', 5)) / 2
            impact_score = (scores.get('culture', 5) + scores.get('stability', 5)) / 2
            
            match_score = (
                growth_score * user_values['growth'] +
                balance_score * user_values['balance'] +
                money_score * user_values['money'] +
                impact_score * user_values['impact']
            )
            
            results.append({
                'company': offer.get('company'),
                'values_match_score': round(match_score, 2),
                'breakdown': {
                    '成长性': round(growth_score, 2),
                    '工作平衡': round(balance_score, 2),
                    '经济回报': round(money_score, 2),
                    '社会影响': round(impact_score, 2)
                }
            })
        
        results.sort(key=lambda x: x['values_match_score'], reverse=True)
        return results


def main():
    """测试函数"""
    comparator = OfferComparator()
    
    # 模拟两个测试 Offer
    test_offers = [
        {
            'company': '大厂A',
            'position': '新媒体运营',
            'salary': 15000,
            'scores': {
                'salary': 9,
                'location': 7,
                'career_growth': 8,
                'culture': 6,
                'work_life_balance': 5,
                'benefits': 9,
                'stability': 9,
                'skill_growth': 8
            }
        },
        {
            'company': '创业公司B',
            'position': '用户增长',
            'salary': 12000,
            'scores': {
                'salary': 7,
                'location': 9,
                'career_growth': 9,
                'culture': 9,
                'work_life_balance': 7,
                'benefits': 6,
                'stability': 4,
                'skill_growth': 10
            }
        }
    ]
    
    # 生成报告
    print("正在生成 Offer 对比报告...")
    report = comparator.generate_comparison_markdown(
        test_offers,
        MEMORY_DIR / "offers" / "comparison_v1.md"
    )
    
    # 生成 xlsx 数据
    xlsx_data = comparator.generate_xlsx_data(test_offers)
    print("\nExcel 兼容数据:")
    print(f"  表头: {xlsx_data['headers']}")
    for row in xlsx_data['rows']:
        print(f"  行: {row}")
    
    # 测试决策树
    print("\n正在生成决策树分析...")
    tree = comparator.generate_decision_tree(test_offers)
    print("  决策树结果:")
    for leaf in tree['leaves']:
        print(f"    - {leaf['offer_name']}: {leaf['total_score']}分")
        for step in leaf['path']:
            print(f"      {step['condition']}: {step['answer']}")
    
    # 测试成本效益分析
    print("\n正在生成成本效益分析...")
    cba = comparator.cost_benefit_analysis(test_offers)
    print("  成本效益分析:")
    for item in cba['detail']:
        print(f"    - {item['company']}: 长期收益={item['long_term_benefit']}, 短期成本={item['short_term_cost']}, 净价值={item['net_value']}, ROI等级={item['roi_level']}")
    
    # 测试价值观匹配度
    print("\n正在生成价值观匹配度评估...")
    values = comparator.values_match_analysis(test_offers)
    print("  价值观匹配度:")
    for item in values:
        print(f"    - {item['company']}: 总匹配度={item['values_match_score']}")
        print(f"      成长性={item['breakdown']['成长性']}, 工作平衡={item['breakdown']['工作平衡']}, 经济回报={item['breakdown']['经济回报']}, 社会影响={item['breakdown']['社会影响']}")
    
    print("\n✓ Offer 比较引擎测试完成！")
    print("✓ 加权评分法已实现")
    print("✓ 决策矩阵已生成")
    print("✓ SWOT 分析已集成")
    print("✓ 决策树方法已实现")
    print("✓ 成本效益分析已实现")
    print("✓ 价值观匹配度评估已实现")


if __name__ == "__main__":
    main()
