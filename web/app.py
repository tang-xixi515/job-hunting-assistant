"""
Job Hunting Assistant - Web 模式 (Flask)

提供一套对齐纯前端版（modules/web-app）的网页交互界面，含 12 个模块：
  - 职业规划 / 简历生成 / JD分析 / 面试模拟 / 面试复盘 / 日程管理 / 公司评价 /
    辅助抉择 / Offer比较 / 测评刷题 / 求职画像(profile) / 面试记录(iv-rec)

设计要点：
  - 不依赖任何特定 AI 平台：通过 core.AIProviderFactory 动态加载 providers/*。
  - 未配置 API Key 或未安装 SDK 时自动降级为「演示模式」，页面照常可访问，
    并在结果区提示如何配置，便于收包人「开箱即看」。
  - 求职画像(profile)：6 维自评 + 跨模块信号/时间线聚合 + 服务端渲染 SVG 雷达。
  - 面试复盘复刻纯前端版的 rv2 结构化 40 字段复盘。
  - 测评刷题直接转发 modules/question-bank/quiz.html（单文件离线题库）。
"""

import os
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    send_from_directory,
    jsonify,
    Response,
)

from web import store

BASE = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"
DATA_DIR = BASE / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 默认配置（当 config 缺失 / 无法加载时使用，使 Web 总能启动）
# ---------------------------------------------------------------------------
class _DefaultConfig:
    """内存默认配置：local 提供商、无 key（演示模式）。"""

    def __init__(self):
        self.config = {
            "ai": {
                "active_provider": "local",
                "providers": {
                    "openai": {"api_key": "YOUR_OPENAI_API_KEY", "base_url": "https://api.openai.com/v1", "model": "gpt-4o"},
                    "gemini": {"api_key": "YOUR_GEMINI_API_KEY", "model": "gemini-1.5-pro"},
                    "claude": {"api_key": "YOUR_CLAUDE_API_KEY", "model": "claude-3-5-sonnet-20240620"},
                    "local": {"base_url": "http://localhost:11434", "model": "llama3"},
                },
            }
        }

    def get_ai_config(self):
        p = self.config["ai"]["active_provider"]
        return {"provider": p, "config": self.config["ai"]["providers"][p]}

    def get_storage_config(self):
        return {"type": "local", "base_path": str(DATA_DIR)}

    def get_app_config(self):
        return {"default_language": "zh-CN", "log_level": "INFO"}


def _resolve_config(config):
    if config is not None:
        return config
    try:
        from core.config_manager import ConfigManager
        return ConfigManager("config/ai_providers.yaml")
    except Exception:
        return _DefaultConfig()


def _build_ai_service(config):
    """构建 AI 服务实例；任何异常都返回 None（触发降级）。"""
    try:
        from core.ai_service_interface import AIProviderFactory
        ai = config.get_ai_config()
        return AIProviderFactory.create_provider(ai["provider"], ai["config"])
    except Exception:
        return None


def _provider_status(config):
    try:
        ai = config.get_ai_config()
        pcfg = ai["config"]
        provider = ai["provider"]
        configured = True
        if provider != "local":
            key = pcfg.get("api_key")
            if not key or str(key).startswith("YOUR_"):
                configured = False
        return {"provider": provider, "model": pcfg.get("model"), "configured": configured}
    except Exception:
        return {"provider": None, "model": None, "configured": False}


# ---------------------------------------------------------------------------
# 模块定义 & 表单字段 & 提示词
# ---------------------------------------------------------------------------
MODULES = [
    {"key": "career", "name": "职业规划", "icon": "🧭", "desc": "生活驱动：先想清楚想要的生活，再倒推职业方向（约 15 道引导式问题）", "fields": [
        # 第一步 · 破冰
        {"name": "_s1", "type": "section", "label": "🌅 第一步 · 破冰：想象你理想的生活"},
        {"name": "ideal_day", "label": "想象 5 年后的一个普通周三清晨，你醒来后理想的一天是怎样的？", "type": "textarea",
         "placeholder": "从睁眼到睡下，描述你希望的生活方式、节奏、身边的人、做的事"},
        # 第二步 · 现状锚点
        {"name": "_s2", "type": "section", "label": "📍 第二步 · 现状锚点"},
        {"name": "current_role", "label": "你现在的职业方向 / 身份", "type": "text",
         "placeholder": "例如：大三计算机专业 / 工作3年的销售 / 待业转行"},
        {"name": "satisfaction", "label": "对现状的满意度（1-10，1 很痛苦 → 10 很满意）", "type": "number",
         "placeholder": "例如 4"},
        {"name": "pain_point", "label": "当前最让你不舒服 / 痛苦的点", "type": "textarea",
         "placeholder": "具体是什么卡住了你"},
        # 第三步 · 硬数据采集
        {"name": "_s3", "type": "section", "label": "💰 第三步 · 硬数据采集"},
        {"name": "age", "label": "年龄", "type": "number", "placeholder": "例如 22"},
        {"name": "income_now", "label": "当前年收入（万元）", "type": "number", "placeholder": "例如 15"},
        {"name": "income_expect", "label": "期望年收入（万元）", "type": "number", "placeholder": "例如 40"},
        {"name": "work_hours", "label": "可接受每周工时", "type": "number", "placeholder": "例如 50"},
        {"name": "city_pref", "label": "城市偏好", "type": "text", "placeholder": "例如：一线城市 / 老家省会 / 远程"},
        # 第四步 · 生活画像 6 维度
        {"name": "_s4", "type": "section", "label": "🎨 第四步 · 生活画像（6 维度）"},
        {"name": "escape", "label": "1) 你最想逃离的是什么？", "type": "textarea",
         "placeholder": "现状里让你想逃开的人 / 事 / 环境"},
        {"name": "ideal_workday", "label": "2) 你理想的工作日类型是？", "type": "select",
         "options": ["朝九晚五稳定", "弹性自由", "高强度高回报", "创业 / 奔波"]},
        {"name": "value_order", "label": "3) 人生价值排序（请排序并简述理由）", "type": "textarea",
         "placeholder": "在 钱 / 稳定 / 自由 / 成就感 / 亲密关系 / 社会价值 中，按重要性写出你的顺序"},
        {"name": "pain_tolerance", "label": "4) 痛苦忍受度：为换取想要的生活，哪些苦你能承受？", "type": "textarea",
         "placeholder": "例如：能承受加班，但受不了长期异地；能承受低薪起步，但不能没有成长"},
        {"name": "interest_strength", "label": "5) 你的兴趣与优势是什么？", "type": "textarea",
         "placeholder": "你做起来有成就感、且相对擅长的事"},
        {"name": "success_def", "label": "6) 你如何定义「成功」？", "type": "textarea",
         "placeholder": "成功对你个人意味着什么"},
        # 第五步 · 矛盾自查（可选）
        {"name": "_s5", "type": "section", "label": "⚡ 第五步 · 矛盾自查（可选）"},
        {"name": "conflict", "label": "你觉得自己需求里有没有互相冲突的地方？（可选，留空 AI 也会帮你侦测）", "type": "textarea",
         "placeholder": "例如：既想要高薪又想要朝九晚五"},
    ]},
    {"key": "resume", "name": "简历生成", "icon": "📄", "desc": "按结构化信息 + 目标 JD 生成一页式简历（支持 STAR 亮点挖掘）", "fields": [
        {"name": "_r1", "type": "section", "label": "🪪 第一步 · 基本信息"},
        {"name": "name", "label": "姓名", "type": "text", "placeholder": "张三"},
        {"name": "title", "label": "求职意向 / 目标岗位", "type": "text", "placeholder": "后端开发工程师"},
        {"name": "contact", "label": "联系方式", "type": "text", "placeholder": "电话 / 邮箱"},
        {"name": "city", "label": "意向城市", "type": "text", "placeholder": "如：上海 / 远程"},
        {"name": "years", "label": "工作年限", "type": "text", "placeholder": "如：应届 / 3年 / 8年"},
        {"name": "_r2", "type": "section", "label": "🎓 第二步 · 教育背景"},
        {"name": "education", "label": "教育背景（每段：学校 / 专业 / 学历 / 时间，可附 GPA）", "type": "textarea",
         "placeholder": "XX大学 计算机科学 本科 2019-2023（GPA 3.8/4.0）"},
        {"name": "_r3", "type": "section", "label": "💼 第三步 · 工作 / 实习经历（核心，建议 STAR 法则 + 量化）"},
        {"name": "experience", "label": "工作 / 实习经历（可多段；每段：公司 / 岗位 / 时间 / 你做了什么 / 量化成果）", "type": "textarea",
         "placeholder": "XX公司 后端实习 2024.06-2024.09\n- 负责订单服务重构，QPS 从 1k 提升到 5k，P99 延时下降 40%\n- 独立完成支付回调模块，上线后覆盖 30% 流量"},
        {"name": "_r4", "type": "section", "label": "🚀 第四步 · 项目经历"},
        {"name": "projects", "label": "项目经历（每个：项目名称 / 你的角色 / 技术栈 / 成果）", "type": "textarea",
         "placeholder": "校园二手交易平台｜后端负责人｜Spring Boot + Redis｜DAU 2000+"},
        {"name": "_r5", "type": "section", "label": "🛠 第五步 · 技能与证书"},
        {"name": "skills", "label": "技能（编程语言、框架、工具，逗号分隔）", "type": "textarea",
         "placeholder": "Java, Spring Boot, MySQL, Redis, Kubernetes"},
        {"name": "certs", "label": "证书 / 获奖（可选）", "type": "textarea",
         "placeholder": "如：软考高级、ACM 区域银、英语六级"},
        {"name": "_r6", "type": "section", "label": "🏫 第六步 · 校园 / 其他经历（可选）"},
        {"name": "campus", "label": "校园经历 / 社团 / 志愿者等（可选）", "type": "textarea",
         "placeholder": "如：学生会部长，组织 500 人活动"},
        {"name": "_r7", "type": "section", "label": "🎯 第七步 · 目标岗位 JD 与输出"},
        {"name": "jd_target", "label": "目标岗位 JD（粘贴文本，用于针对性优化与匹配度；无则走通用模板）", "type": "textarea",
         "placeholder": "把目标岗位的职位描述粘贴过来，AI 会据此突出关键词、保留高匹配经历"},
        {"name": "photo", "label": "上传照片（可选，会印在导出的简历上）", "type": "file"},
        {"name": "template", "label": "简历排版模板（选「只要 Markdown 文本」则只输出文字，可下载 .md）", "type": "select",
         "options": ["经典蓝", "现代灰", "极简", "左栏深色（含照片栏）", "只要 Markdown 文本"]},
    ]},
    {"key": "jd", "name": "JD分析", "icon": "🔍", "desc": "拆解岗位要求、提炼关键词、评估你与岗位的匹配度", "fields": [
        {"name": "_j1", "type": "section", "label": "📋 第一步 · 岗位 JD"},
        {"name": "jd_text", "label": "粘贴岗位 JD（整段）", "type": "textarea",
         "placeholder": "把招聘网站上的职位描述整段粘贴过来"},
        {"name": "jd_source", "label": "JD 来源", "type": "select",
         "options": ["直接粘贴文本", "招聘链接（请直接粘贴文本，本页不自动抓取）"]},
        {"name": "_j2", "type": "section", "label": "🧍 第二步 · 你的背景"},
        {"name": "my_profile", "label": "你的背景 / 简历要点", "type": "textarea",
         "placeholder": "学历、核心技能、相关经历，用于计算匹配度"},
        {"name": "my_stage", "label": "你当前所处的求职阶段", "type": "select",
         "options": ["应届 / 在校", "1-3 年初级", "3-5 年中级", "5 年以上资深", "转行中"]},
        {"name": "_j3", "type": "section", "label": "🔎 第三步 · 分析侧重"},
        {"name": "focus", "label": "你特别关心 / 想重点确认的维度（可选）", "type": "textarea",
         "placeholder": "如：薪资范围、加班强度、成长空间、团队技术栈"},
        {"name": "predict", "label": "是否附带「可能的面试题预测」", "type": "select",
         "options": ["是，给面试题预测", "否，只做 JD 分析"]},
    ]},
    {"key": "interview-sim", "name": "面试模拟", "icon": "🎤", "desc": "AI 扮演面试官，按真实流程出模拟题并复盘", "fields": [
        {"name": "_i1", "type": "section", "label": "🎯 第一步 · 面试设定"},
        {"name": "position", "label": "应聘岗位 / 行业", "type": "text", "placeholder": "产品经理 / 后端开发"},
        {"name": "interview_type", "label": "面试类型", "type": "select",
         "options": ["初面（综合）", "技术面", "HR 面", "终面", "群面", "不确定"]},
        {"name": "background", "label": "你的背景（学历 / 相关经验）", "type": "textarea",
         "placeholder": "如：本科计算机，2 年后端经验，主要用 Java"},
        {"name": "_i2", "type": "section", "label": "📝 第二步 · 参考 JD 与重点"},
        {"name": "jd_text", "label": "岗位 JD（可选，粘贴后题目更贴合）", "type": "textarea",
         "placeholder": "可选：粘贴目标岗位 JD"},
        {"name": "rounds", "label": "希望模拟的轮数（5-10）", "type": "number", "placeholder": "如 6"},
        {"name": "focus", "label": "想重点练习的题型（可选）", "type": "textarea",
         "placeholder": "如：自我介绍、行为题(STAR)、技术深挖、反问环节"},
    ]},
    {"key": "offer", "name": "Offer比较", "icon": "⚖️", "desc": "多维度加权评分 + 决策矩阵，辅助你做 Offer 决策", "fields": [
        {"name": "_o1", "type": "section", "label": "🧮 第一步 · 决策方法"},
        {"name": "method", "label": "选择决策方法", "type": "select",
         "options": ["加权评分法（按权重打分排序）", "决策矩阵（多维度对比表）", "SWOT 分析", "决策树", "成本效益分析", "价值观匹配度评估"]},
        {"name": "_o2", "type": "section", "label": "⚖️ 第二步 · 你关心的维度与权重（加权评分法用，可留空走默认）"},
        {"name": "w_salary", "label": "薪资待遇 权重(0-100)", "type": "number", "placeholder": "20"},
        {"name": "w_location", "label": "工作地点/通勤 权重(0-100)", "type": "number", "placeholder": "15"},
        {"name": "w_growth", "label": "发展前景 权重(0-100)", "type": "number", "placeholder": "20"},
        {"name": "w_culture", "label": "公司文化 权重(0-100)", "type": "number", "placeholder": "10"},
        {"name": "w_intensity", "label": "工作强度 权重(0-100)", "type": "number", "placeholder": "10"},
        {"name": "w_welfare", "label": "福利待遇 权重(0-100)", "type": "number", "placeholder": "10"},
        {"name": "w_stability", "label": "稳定性 权重(0-100)", "type": "number", "placeholder": "10"},
        {"name": "w_personal", "label": "个人成长 权重(0-100)", "type": "number", "placeholder": "5"},
        {"name": "w_balance", "label": "生活平衡 权重(0-100)", "type": "number", "placeholder": "5"},
        {"name": "w_other", "label": "其他个性化维度（名称+权重，可选）", "type": "textarea", "placeholder": "如：离家距离 5"},
        {"name": "_o3", "type": "section", "label": "📊 第三步 · 各 Offer 信息（可填 2-3 个，空白的会被忽略）"},
        {"name": "o1_tag", "label": "Offer 1 · 公司 / 岗位", "type": "text", "placeholder": "如：字节跳动 后端"},
        {"name": "o1_salary", "label": "Offer 1 · 年薪(万元)", "type": "number", "placeholder": "40"},
        {"name": "o1_location", "label": "Offer 1 · 工作地点", "type": "text", "placeholder": "北京"},
        {"name": "o1_commute", "label": "Offer 1 · 通勤(分钟)", "type": "number", "placeholder": "40"},
        {"name": "o1_intensity", "label": "Offer 1 · 加班强度(1-5，1最轻松)", "type": "number", "placeholder": "3"},
        {"name": "o1_growth", "label": "Offer 1 · 成长空间(1-5)", "type": "number", "placeholder": "4"},
        {"name": "o1_culture", "label": "Offer 1 · 团队文化(1-5)", "type": "number", "placeholder": "4"},
        {"name": "o1_stability", "label": "Offer 1 · 稳定性(1-5)", "type": "number", "placeholder": "3"},
        {"name": "o1_welfare", "label": "Offer 1 · 福利待遇(1-5)", "type": "number", "placeholder": "4"},
        {"name": "o1_note", "label": "Offer 1 · 一句话备注", "type": "text", "placeholder": "如：业务前景好但加班多"},
        {"name": "o2_tag", "label": "Offer 2 · 公司 / 岗位", "type": "text", "placeholder": "如：某国企 后端"},
        {"name": "o2_salary", "label": "Offer 2 · 年薪(万元)", "type": "number", "placeholder": "30"},
        {"name": "o2_location", "label": "Offer 2 · 工作地点", "type": "text", "placeholder": "老家省会"},
        {"name": "o2_commute", "label": "Offer 2 · 通勤(分钟)", "type": "number", "placeholder": "20"},
        {"name": "o2_intensity", "label": "Offer 2 · 加班强度(1-5，1最轻松)", "type": "number", "placeholder": "2"},
        {"name": "o2_growth", "label": "Offer 2 · 成长空间(1-5)", "type": "number", "placeholder": "3"},
        {"name": "o2_culture", "label": "Offer 2 · 团队文化(1-5)", "type": "number", "placeholder": "4"},
        {"name": "o2_stability", "label": "Offer 2 · 稳定性(1-5)", "type": "number", "placeholder": "5"},
        {"name": "o2_welfare", "label": "Offer 2 · 福利待遇(1-5)", "type": "number", "placeholder": "4"},
        {"name": "o2_note", "label": "Offer 2 · 一句话备注", "type": "text", "placeholder": "如：稳定但成长慢"},
        {"name": "o3_tag", "label": "Offer 3 · 公司 / 岗位", "type": "text", "placeholder": "如：某外企 后端"},
        {"name": "o3_salary", "label": "Offer 3 · 年薪(万元)", "type": "number", "placeholder": "35"},
        {"name": "o3_location", "label": "Offer 3 · 工作地点", "type": "text", "placeholder": "上海"},
        {"name": "o3_commute", "label": "Offer 3 · 通勤(分钟)", "type": "number", "placeholder": "30"},
        {"name": "o3_intensity", "label": "Offer 3 · 加班强度(1-5，1最轻松)", "type": "number", "placeholder": "3"},
        {"name": "o3_growth", "label": "Offer 3 · 成长空间(1-5)", "type": "number", "placeholder": "4"},
        {"name": "o3_culture", "label": "Offer 3 · 团队文化(1-5)", "type": "number", "placeholder": "3"},
        {"name": "o3_stability", "label": "Offer 3 · 稳定性(1-5)", "type": "number", "placeholder": "4"},
        {"name": "o3_welfare", "label": "Offer 3 · 福利待遇(1-5)", "type": "number", "placeholder": "5"},
        {"name": "o3_note", "label": "Offer 3 · 一句话备注", "type": "text", "placeholder": "如：福利好但晋升慢"},
        {"name": "_o4", "type": "section", "label": "💡 第四步 · 补充"},
        {"name": "note", "label": "其他补充说明 / 你的纠结点（可选）", "type": "textarea",
         "placeholder": "如：其实我更看重成长，但家人希望稳定"},
    ]},
    {"key": "interview-review", "name": "面试复盘", "icon": "📝", "desc": "引导式回顾真实面试经历", "fields": []},
    {"key": "schedule", "name": "日程管理", "icon": "📅", "desc": "记录面试安排、生成提醒清单，导出 .ics 日历（对齐纯前端版的离线日历能力）", "fields": []},
    {"key": "company", "name": "公司评价", "icon": "🏢", "desc": "结构化搜集 + AI 评估：六维度研判、风险雷达、谈薪与面试建议", "fields": [
        {"name": "_c1", "type": "section", "label": "🏢 第一步 · 公司基本信息"},
        {"name": "co_name", "label": "公司名称", "type": "text", "placeholder": "例如：某跳动 / 某国企"},
        {"name": "_c2", "type": "section", "label": "🔎 第二步 · 自查指引（去哪查、查什么）"},
        {"name": "_c_guide", "type": "info", "content": "<h4>🔍 公司背景速查清单（网页不爬数据，按维度去对应平台自查）</h4><table><tr><th>查什么</th><th>去哪查</th></tr><tr><td>工商/成立时间/注册资本/法定代表人</td><td>天眼查、企查查、国家企业信用信息公示系统</td></tr><tr><td>融资/轮次/母公司/股权</td><td>企查查融资历程、IT桔子、官网「关于我们」</td></tr><tr><td>主营业务/产品/客户</td><td>官网、公众号、招股书、行业研报</td></tr><tr><td>员工规模/办公地点</td><td>LinkedIn、脉脉、招聘页在招岗位数量</td></tr><tr><td>口碑/加班/薪资/管理风格</td><td>看准网、脉脉职言、牛客、小红书</td></tr><tr><td>劳动纠纷/投诉/裁撤</td><td>黑猫投诉、裁判文书网、搜「公司名+裁员/仲裁」</td></tr><tr><td>近期负面/舆情</td><td>百度新闻、微信搜一搜、知乎</td></tr></table><p style='margin:8px 0 0'>把结论填进下方「已搜集信息」，再点生成评估报告即可（也可先在 JD分析 页点「🔍 公司背景速查」自动带入公司名）。</p>"},
        {"name": "co_info", "label": "你已搜集到的信息（按上述维度整理）", "type": "textarea",
         "placeholder": "例如：\n- 薪资：脉脉上 base 25k*16，年终 2-4 个月\n- 加班：看准网普遍反映 21:00 后下班\n- 团队：业务线较新，owner 直接带\n- 前景：所在赛道今年融资尚可"},
        {"name": "_c3", "type": "section", "label": "⚠️ 第三步 · 你特别想确认 / 担心的点（可选）"},
        {"name": "co_focus", "label": "你最关心或最担心的维度 / 传言（可选）", "type": "textarea",
         "placeholder": "例如：传闻要走外包编制，想确认；担心 35 岁优化"},
    ]},
    {"key": "decision", "name": "辅助抉择", "icon": "🤔", "desc": "选一种决策方法，AI 帮你把选项拆开、加权、给权衡建议（最终决定权在你）", "fields": [
        {"name": "_d1", "type": "section", "label": "🧮 第一步 · 决策方法"},
        {"name": "dc_method", "label": "选择决策方法", "type": "select",
         "options": ["加权评分法", "SWOT分析", "决策树", "成本效益分析"]},
        {"name": "_d2", "type": "section", "label": "🎯 第二步 · 核心抉择与选项"},
        {"name": "dc_question", "label": "你面临的核心抉择是什么？", "type": "textarea",
         "placeholder": "例如：要不要接 A 公司的 offer，还是再等等 B 公司"},
        {"name": "dc_options", "label": "候选选项（每行一个，建议 2-4 个）", "type": "textarea",
         "placeholder": "A 公司（高薪但加班）\nB 公司（稳定但成长慢）\n先不接，继续面"},
        {"name": "_d3", "type": "section", "label": "📝 第三步 · 按所选方法补充关键信息"},
        {"name": "dc_detail", "label": "补充信息：加权法写「维度+权重/打分」；SWOT 写各维度要点；决策树写关键条件；成本效益写收益与成本", "type": "textarea",
         "placeholder": "例如（加权法）：\n薪资 30 / 成长 25 / 稳定 20 / 生活平衡 15 / 地点 10\nA：薪资9 成长8 稳定4 平衡3 地点7\nB：薪资6 成长5 稳定9 平衡8 地点8"},
    ]},
    {"key": "quiz", "name": "测评刷题", "icon": "🧠", "desc": "727 道北森题库离线练习", "fields": []},
    {"key": "profile", "name": "求职画像", "icon": "📊", "desc": "6 维能力自评 + 跨模块信号/时间线聚合，生成雷达画像与匹配建议（对齐纯前端版「我的求职画像」）", "fields": []},
    {"key": "iv-rec", "name": "面试记录", "icon": "🎙️", "desc": "面试中随时记录问答要点与自评，AI 即时生成亮点/不足/话术改进（对应纯前端版「面试录音笔记」）", "fields": []},
]

MODULE_MAP = {m["key"]: m for m in MODULES}


def _build_prompt(module_key, form):
    if module_key == "career":
        mapping = [
            ("ideal_day", "🌅 理想生活画面（5年后普通周三）"),
            ("current_role", "📍 当前身份/方向"),
            ("satisfaction", "现状满意度(1-10)"),
            ("pain_point", "当前最痛苦的点"),
            ("age", "年龄"),
            ("income_now", "当前年收入(万元)"),
            ("income_expect", "期望年收入(万元)"),
            ("work_hours", "可接受每周工时"),
            ("city_pref", "城市偏好"),
            ("escape", "想逃离什么"),
            ("ideal_workday", "理想工作日类型"),
            ("value_order", "人生价值排序"),
            ("pain_tolerance", "痛苦忍受度"),
            ("interest_strength", "兴趣与优势"),
            ("success_def", "成功定义"),
            ("conflict", "自述矛盾点(可选)"),
        ]
        lines = [f"- {label}：{(form.get(key) or '').strip()}" for key, label in mapping if (form.get(key) or '').strip()]
        user_content = "\n".join(lines) if lines else "（用户暂未填写具体内容，请先引导其完成上方问卷）"
        return [
            {"role": "system", "content": "你是资深职业规划师，风格务实、有共情，严格遵循「生活驱动」方法论：职业只是兑换生活的工具，不是人生目的。\n请基于用户填写的引导式问卷，按以下结构输出中文 Markdown：\n1) 生活画像：从问卷中提炼用户真正想要的生活、底线与驱动力；\n2) 矛盾侦测：主动指出用户需求中相互冲突的点（如高薪 vs 朝九晚五、自由 vs 稳定），并给出取舍建议；\n3) 适配职业方向：\n   - A类（喜欢 + 能兑换想要的生活）：1-2 个方向；\n   - B类（不喜欢 + 但能稳定兑换、且痛苦可承受）：1-2 个方向；\n   每个方向写明「能给你什么生活 / 要付出什么代价」；\n4) 三年成长路径：按阶段（0-6月 / 6-12月 / 1-3年）给出可执行的行动时间轴；\n5) 风险提示。\n最后附一段 JSON 结构化职业画像（字段：life_goal, pain_points, values_order, a_directions, b_directions, contradictions, three_year_path），便于外部消费。"},
            {"role": "user", "content": f"用户的职业规划问卷：\n{user_content}"},
        ]
    if module_key == "resume":
        rmap = [
            ("name", "姓名"), ("title", "求职意向"), ("contact", "联系方式"),
            ("city", "意向城市"), ("years", "工作年限"), ("education", "教育背景"),
            ("experience", "工作/实习经历"), ("projects", "项目经历"),
            ("skills", "技能"), ("certs", "证书/获奖"), ("campus", "校园/其他经历"),
            ("jd_target", "目标岗位JD"),
        ]
        rlines = [f"- {lbl}：{(form.get(k) or '').strip()}" for k, lbl in rmap if (form.get(k) or '').strip()]
        rcontent = "\n".join(rlines) if rlines else "（用户暂未填写，请先引导完成上方表单）"
        tmpl = (form.get("template") or "").strip()
        if "Markdown" in tmpl or not tmpl:
            fmt_hint = "直接输出中文 Markdown 文本（用户将自行排版或下载 .md）。"
        else:
            fmt_hint = "直接输出中文 Markdown 文本（后续会套用「%s」模板排版并打印）。" % tmpl
        return [
            {"role": "system", "content": "你是资深简历顾问。【严禁编造】绝不允许臆测或虚构任何用户未提供的公司、项目、数字、百分比、排名、奖项或成果——只能基于用户提供的真实素材，对表达做重写润色、结构化与量化；量化仅可使用用户已明确写出的数字，不得自行估算或编造。要求：1) 用 STAR 法则重写经历，动词开头、条理清晰；2) 若提供 JD，据此突出关键词、保留高匹配经历、弱化无关内容；3) 内容压缩到一页 A4，AI 自行判断优先级；4) 结构含：个人信息、求职意向、个人简介、工作/实习经历、项目经历、教育背景、技能与证书；5) 文末附「简历亮点(3-5个)」与「改进建议」；6) 若某段经历缺少量化成果或关键细节，不要替用户虚构，而是在「改进建议」中用「⚠️ 需你补充的真实信息」列出以提问方式引导用户补全。%s 中文。" % fmt_hint},
            {"role": "user", "content": f"用户的简历素材：\n{rcontent}"},
        ]
    if module_key == "jd":
        my = (form.get("my_profile") or "").strip()
        stage = (form.get("my_stage") or "").strip()
        focus = (form.get("focus") or "").strip()
        predict = (form.get("predict") or "").strip()
        extra = ""
        if my: extra += f"\n\n我的背景：\n{my}"
        if stage: extra += f"\n\n我所处的阶段：{stage}"
        if focus: extra += f"\n\n我特别关心的维度：{focus}"
        do_predict = "是" in predict
        sys_c = ("你是一位招聘专家。请分析这份 JD：1) 岗位核心职责；2) 硬性要求 vs 软性要求；3) 关键词清单（用于简历优化）；4) 基于用户背景的匹配度评估（给出百分比并说明依据）；5) 准备建议。")
        if do_predict:
            sys_c += "6) 可能的面试题预测（分行为/专业/开放三类，各给 2-3 道）。"
        sys_c += "用中文 Markdown。"
        return [
            {"role": "system", "content": sys_c},
            {"role": "user", "content": f"岗位 JD：\n{(form.get('jd_text') or '').strip()}{extra}"},
        ]
    if module_key == "interview-sim":
        itype = (form.get("interview_type") or "综合").strip()
        bg = (form.get("background") or "").strip()
        jd = (form.get("jd_text") or "").strip()
        rounds = (form.get("rounds") or "6").strip()
        focus = (form.get("focus") or "").strip()
        extra = f"\n面试类型：{itype}"
        if bg: extra += f"\n候选人背景：{bg}"
        if jd: extra += f"\n参考 JD：\n{jd}"
        if rounds: extra += f"\n希望模拟轮数：{rounds}"
        if focus: extra += f"\n想重点练习的题型：{focus}"
        return [
            {"role": "system", "content": f"你是一位严谨的面试官。请扮演面试官，针对该岗位设计一场模拟面试：1) 按真实流程出 {rounds} 轮题，覆盖 自我介绍、行为题(STAR)、专业技术题、情景模拟题、反问环节指导；2) 每题标注「考察点」与「优秀回答要点」；3) 最后给出模拟后的复盘评估维度（回答完整性/逻辑清晰度/STAR 应用/量化展示）与改进建议。用中文 Markdown。"},
            {"role": "user", "content": f"岗位：{(form.get('position') or '').strip()}{extra}"},
        ]
    if module_key == "offer":
        method = (form.get("method") or "加权评分法").strip()
        dims = [
            ("w_salary", "薪资待遇"), ("w_location", "工作地点/通勤"), ("w_growth", "发展前景"),
            ("w_culture", "公司文化"), ("w_intensity", "工作强度"), ("w_welfare", "福利待遇"),
            ("w_stability", "稳定性"), ("w_personal", "个人成长"), ("w_balance", "生活平衡"),
        ]
        wlines = [f"- {lbl}：{(form.get(k) or '').strip() or '默认'}" for k, lbl in dims]
        wother = (form.get("w_other") or "").strip()
        offers = []
        for i in range(1, 4):
            tag = (form.get(f"o{i}_tag") or "").strip()
            if not tag:
                continue
            offers.append({k: (form.get(f"o{i}_{k}") or "").strip() for k in
                           ["tag", "salary", "location", "commute", "intensity", "growth", "culture", "stability", "welfare", "note"]})
            offers[-1]["tag"] = tag
        offer_text = "\n".join(
            f"【{o['tag']}】" + "；".join(f"{k}:{v}" for k, v in o.items() if k != "tag" and v)
            for o in offers
        ) or "（未填写 Offer）"
        note = (form.get("note") or "").strip()
        sys_c = ("你是一位职业顾问。请基于用户提供的「决策方法、维度权重、各 Offer 原始数据」做 Offer 决策分析。"
                 "若方法为加权评分法：对每个 Offer 的各维度按 1-10 打分，结合权重计算加权总分并排名，输出决策矩阵表格(Markdown)与排名；"
                 "若为 SWOT：对每个 Offer 输出 优势/劣势/机会/威胁；若为决策树/成本效益/价值观匹配，则按对应方法分析。"
                 "无论哪种方法，都要给出：1) 多维度对比表；2) 推荐结论与权衡理由；3) 谈判建议；4) 风险提示。用中文 Markdown，表格用 Markdown 语法。")
        user = (f"决策方法：{method}\n\n维度权重（加权评分法用）：\n" + "\n".join(wlines)
                + (f"\n其他维度：{wother}" if wother else "")
                + f"\n\n各 Offer 信息：\n{offer_text}"
                + (f"\n\n用户补充/纠结点：{note}" if note else ""))
        return [{"role": "system", "content": sys_c}, {"role": "user", "content": user}]
    if module_key == "company":
        name = (form.get("co_name") or "").strip()
        info = (form.get("co_info") or "").strip()
        focus = (form.get("co_focus") or "").strip()
        extra = ""
        if focus:
            extra += f"\n\n用户特别想确认/担心的点：{focus}"
        return [
            {"role": "system", "content": "你是公司研究顾问，风格冷静、客观、强调信息溯源与风险意识。请基于用户提供的公司名与已搜集信息，输出中文 Markdown：\n1) 信息可信度提示：说明这些信息的来源性质（员工匿名曝光/官方/第三方），提醒交叉验证；\n2) 六维度研判：薪资水平 / 加班强度 / 团队氛围 / 发展前景 / 稳定性 / 管理层，逐维度结合已知信息给「判断 + 置信度 + 待核实项」；\n3) 风险雷达（🔴 red flags）：列出需警惕的信号；\n4) 面试 / 谈薪建议：针对该司的具体准备要点与谈判锚点；\n5) 信息缺口清单：还该去哪些渠道（看准/脉脉/Glassdoor/知乎等）补什么。\n不要编造用户未提供的信息，未知项明确标注「待核实」。"},
            {"role": "user", "content": f"公司：{name or '（未填）'}\n\n已搜集信息：\n{info or '（待补充）'}{extra}"},
        ]
    if module_key == "decision":
        method = (form.get("dc_method") or "加权评分法").strip()
        q = (form.get("dc_question") or "").strip()
        opts = (form.get("dc_options") or "").strip()
        detail = (form.get("dc_detail") or "").strip()
        method_sys = {
            "加权评分法": "用加权评分法：帮用户把选项按各维度打分、结合权重算加权总分并排名，输出决策矩阵(Markdown 表格)与权衡理由。",
            "SWOT分析": "用 SWOT 分析：对整体处境或各选项做 优势/劣势/机会/威胁 拆解，给交叉策略(SO/ST/WO/WT)与结论。",
            "决策树": "用决策树：把关键条件拆成决策节点（是/否），给出推荐路径、最优/最差分支与止损点。",
            "成本效益分析": "用成本效益分析：量化长期收益 vs 短期成本，给出净收益判断与回本/风险考量。",
        }.get(method, "用结构化方法分析并给权衡建议。")
        user = (f"决策方法：{method}\n\n核心抉择：{q or '（未填）'}\n\n候选选项：\n{opts or '（未填）'}"
                + (f"\n\n补充信息：\n{detail}" if detail else ""))
        return [
            {"role": "system", "content": f"你是决策顾问，风格理性、不替用户做决定。{method_sys}\n无论哪种方法，都要输出：1) 选项对比；2) 推荐倾向与权衡理由；3) 需要用户自己拍板的关键点；4) 风险提示。\n用中文 Markdown，表格用 Markdown 语法。最后强调：最终决定权在用户本人。"},
            {"role": "user", "content": user},
        ]
    if module_key == "profile":
        person = form.get("person") or {}
        name = (person.get("name") or "").strip()
        target = (person.get("target") or "").strip()
        stage = (person.get("stage") or "").strip()
        sc = form.get("scores") or {}
        dim_lines = []
        for d in store.PROFILE_DIMS:
            v = sc.get(d["k"], 6)
            dim_lines.append(f"- {d['label']}：{v}/10（{d['hint']}）")
        signals = form.get("signals") or {}
        timeline = form.get("timeline") or []
        tl_text = "\n".join(
            f"- {t.get('ts','')[:8]} ｜ {t.get('kind','')} ｜ {t.get('round','')} ｜ {t.get('company','')}{(' · '+t.get('job','')) if t.get('job') else ''}{(' 自评 '+str(t['self'])+'/10') if t.get('self') is not None else ''}"
            for t in timeline
        ) or "（暂无模拟/复盘记录）"
        sig_text = "；".join(f"{k} {v} 次" for k, v in signals.items() if v) or "（暂无）"
        user = (f"画像对象：{name or '（未填姓名）'} ｜ 目标岗位：{target or '未填'} ｜ 阶段：{stage or '未填'}\n\n"
                 f"【6 维自评】\n" + "\n".join(dim_lines) + "\n\n"
                 f"【跨模块使用痕迹】{sig_text}\n\n"
                 f"【面试成长时间线】\n{tl_text}")
        return [
            {"role": "system", "content": "你是求职画像教练。请基于用户的 6 维自评、目标岗位、阶段，以及跨模块使用痕迹与面试成长时间线，输出中文 Markdown：\n1) 六维强弱项解读（强项如何放大、弱项如何补）；\n2) 一句话画像（用「特质契合/复盘意识/方向清晰度」等维度概括这是个怎样的求职者）；\n3) 与目标岗位的匹配度判断 + 3 个最该提升的维度（排优先级）；\n4) 下一步行动建议（结合时间线里暴露的薄弱轮次/题型）。\n理性、具体、可操作。最后强调：这是辅助参考，方向最终由用户自己定。"},
            {"role": "user", "content": user},
        ]
    if module_key == "iv-rec":
        company = (form.get("company") or "").strip()
        job = (form.get("job") or "").strip()
        rnd = (form.get("round") or "").strip()
        date_s = (form.get("date") or "").strip()
        qa = (form.get("qa") or "").strip()
        notes = (form.get("notes") or "").strip()
        self_eval = (form.get("self_eval") or "").strip()
        user = (f"面试：{company or '（未填）'} {job or ''} ｜ 轮次：{rnd or '未填'} ｜ 日期：{date_s or '未填'}\n\n"
                 f"【问答记录 / 现场笔记】\n{qa or '（未记录）'}\n\n"
                 f"【其他笔记】\n{notes or '（无）'}\n\n"
                 f"【本人即时自评】{self_eval or '（未评）'}/10")
        return [
            {"role": "system", "content": "你是面试记录分析师。用户会给你一场真实面试的问答记录与现场笔记（可能是零散草稿）。请整理并输出中文 Markdown：\n1) 问答亮点还原（挑出答得好的点，并说明为什么好）；\n2) 可改进点（哪些问题没答好、哪里卡壳、如何补）；\n3) 话术改进（针对薄弱环节给 1-2 句可直接用的表达）；\n4) 下一轮同类面试的准备清单（结合本次暴露的盲区）。\n条理清晰、围绕事实、可操作。"},
            {"role": "user", "content": user},
        ]
    return [{"role": "system", "content": "你是求职助手。"}, {"role": "user", "content": str(form)}]


# 演示模式兜底内容（未配置 key 时展示，让用户看到效果）
DEMO = {
    "career": "（演示内容）配置 API Key 后，这里会基于你填写的 15 道引导式问卷生成职业规划：生活画像 → 矛盾侦测 → A类/B类职业方向 → 三年成长路径 → 风险提示，并附 JSON 结构化画像。",
    "resume": "（演示内容）配置 API Key 后，这里会按你填写的基本信息/教育/工作实习(STAR)/项目/技能 + 目标 JD，生成一页式量化简历，并附亮点与改进建议。",
    "jd": "（演示内容）配置 API Key 后，这里会拆解 JD 职责与要求、提炼关键词、按你的背景给出匹配度百分比，并（可选）预测面试题。",
    "interview-sim": "（演示内容）配置 API Key 后，这里会按你设定的岗位/面试类型/轮数，扮演面试官出模拟题（含考察点与回答要点）并给出复盘。",
    "offer": "（演示内容）配置 API Key 后，这里会按你选的决策方法 + 维度权重 + 各 Offer 原始数据，做加权评分、决策矩阵、排名与谈判建议。",
    "company": "（演示内容）配置 API Key 后，这里会基于公司名与你搜集的信息，生成六维度研判 + 风险雷达 + 面试/谈薪建议 + 信息缺口清单。",
    "decision": "（演示内容）配置 API Key 后，这里会按你选的决策方法（加权/SWOT/决策树/成本效益），结合你的选项与补充信息，生成决策分析报告与权衡建议。",
    "profile": "（演示内容）配置 API Key 后，这里会基于你的 6 维自评 + 跨模块痕迹 + 成长时间线，生成强弱项解读、一句话画像、目标岗位匹配度与下一步行动。下方雷达为按自评算出的规则版，可先看。",
    "iv-rec": "（演示内容）配置 API Key 后，这里会把你记录的问答与笔记整理成「亮点还原 / 可改进点 / 话术改进 / 下一轮准备清单」。",
}


def _build_review_report(f):
    """对齐纯前端版 genReviewFull：把 rv2 结构化字段拼成 Markdown 复盘报告。"""
    p = lambda k: (f.get(k) or "—").strip() or "—"
    h = "# 面试复盘报告\n"
    h += f"- 公司/岗位：{p('co')} {p('job')}\n"
    h += f"- 日期：{p('date')} ｜ 类型：{p('type')} ｜ 时长：{p('len') or '?'}分钟 ｜ 面试官：{p('cnt') or '?'}人 ｜ 难度：{p('diff')}\n\n"
    h += "## 一、难度与状态\n"
    h += f"- 氛围：{p('atm')} ｜ 自评：{p('self') or '?'} /10 ｜ 信心变化：{p('conf')}\n\n"
    h += "## 二、题目回顾\n"
    h += f"- 印象最深：{p('memo').replace(chr(10), '；')}\n"
    h += f"- 答得最好：{p('best')}\n- 答得最差：{p('worst')}\n- 没准备到的：{p('unexp')}\n- 技术深挖：{p('tech')}\n\n"
    h += "## 三、面试官互动\n"
    h += f"- 反应：{p('react')} ｜ 追问：{p('follow')}\n- 我的反问：{p('q')}\n- 肢体语言：{p('body')}\n\n"
    h += "## 四、自我反思\n"
    h += f"- 做得好：{p('well')}\n- 可改进：{p('bad')}\n- 知识盲区：{p('gap')}\n- 沟通问题：{p('comm')}\n\n"
    h += "## 五、结果预判\n"
    h += f"- 通过概率：{p('prob')} ｜ 下一轮：{p('next_sig')}\n- 信号：{p('sig')}\n- 出结果：{p('time')}\n\n"
    h += "## 六、下一步行动\n"
    h += f"- 补知识点：{p('learn')}\n- 重准备：{p('prac')}\n- 简历调整：{p('res')}\n- 跟进：{p('followup')}\n"
    return h


def radar_svg(scores, labels, size=320):
    """生成 6 轴雷达图的纯 SVG（服务端渲染，无需 JS）。返回 SVG 字符串。"""
    import math
    n = len(labels)
    cx = cy = size / 2
    r = size / 2 - 38
    angle = lambda i: -math.pi / 2 + 2 * math.pi * i / n
    pts = [(cx + r * math.cos(angle(i)), cy + r * math.sin(angle(i))) for i in range(n)]
    # 网格圈
    grid = ""
    for step in (0.25, 0.5, 0.75, 1.0):
        gpts = " ".join(f"{cx + r*step*math.cos(angle(i)):.1f},{cy + r*step*math.sin(angle(i)):.1f}" for i in range(n))
        grid += f'<polygon points="{gpts}" fill="none" stroke="#dbe5ff" stroke-width="1"/>'
    # 轴线 + 标签
    axes = ""
    for i, lab in enumerate(labels):
        x2, y2 = pts[i]
        axes += f'<line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#c7d2fe" stroke-width="1"/>'
        lx = cx + (r + 18) * math.cos(angle(i))
        ly = cy + (r + 18) * math.sin(angle(i))
        anchor = "middle"
        if lx < cx - 5: anchor = "end"
        elif lx > cx + 5: anchor = "start"
        axes += f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="11" fill="#374151" text-anchor="{anchor}" dominant-baseline="middle">{lab}</text>'
    # 数据多边形
    vals = [max(1, min(10, scores.get(k, 6))) for k in (d["k"] for d in store.PROFILE_DIMS)]
    dpts = " ".join(f"{cx + r*(v/10)*math.cos(angle(i)):.1f},{cy + r*(v/10)*math.sin(angle(i)):.1f}" for i, v in enumerate(vals))
    poly = f'<polygon points="{dpts}" fill="rgba(37,99,235,.25)" stroke="#2563eb" stroke-width="2"/>'
    dots = "".join(f'<circle cx="{cx + r*(vals[i]/10)*math.cos(angle(i)):.1f}" cy="{cy + r*(vals[i]/10)*math.sin(angle(i)):.1f}" r="2.5" fill="#2563eb"/>' for i in range(n))
    return (f'<svg viewBox="0 0 {size} {size}" width="{size}" height="{size}" '
            f'xmlns="http://www.w3.org/2000/svg">{grid}{axes}{poly}{dots}</svg>')


def _run_module(module_key, form, cfg):
    """调用 AI；失败时降级为演示内容并返回错误说明。"""
    svc = _build_ai_service(cfg)
    if svc is None:
        return DEMO.get(module_key, "（演示内容）配置 API Key 后即可获得真实结果。"), \
            "ℹ️ 当前为演示模式：未检测到可用的 AI 配置。请到「配置」页填写 API Key，或启动本地模型（Ollama）。"
    try:
        msgs = _build_prompt(module_key, form)
        # 注入用户过往记录，让建议保持连贯（「越用越好用」的核心）
        mem = store.build_memory_context(module_key)
        if mem:
            msgs.insert(1 if len(msgs) > 1 else 0,
                        {"role": "system", "content": "【用户过往记录摘要】\n" + mem})
        result = svc.chat_completion(msgs)
        return result, None
    except Exception as e:
        return DEMO.get(module_key, "（演示内容）"), f"⚠️ 调用 AI 失败：{e}"


# ---------------------------------------------------------------------------
# 应用工厂
# ---------------------------------------------------------------------------
def create_app(config=None):
    app = Flask(__name__, template_folder=str(TEMPLATE_DIR))
    app.secret_key = os.urandom(16)

    cfg = _resolve_config(config)
    app.config["JHA_CONFIG"] = cfg

    @app.context_processor
    def inject():
        p = store.load_profile()
        earned = [store.BADGES[b] for b in p["badges"] if b in store.BADGES]
        lv = store.level_info(p)
        used = {m["module"] for m in p["modules_used"]}
        return dict(
            modules=MODULES, provider=_provider_status(cfg),
            profile=p, badges=earned, level=lv,
            used_modules=used, total_modules=len(MODULES),
            total_badges=len(store.BADGES),
        )

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/config", methods=["GET", "POST"])
    def config_page():
        cfg = app.config["JHA_CONFIG"]
        if request.method == "POST":
            provider = request.form.get("provider", "openai")
            api_key = request.form.get("api_key", "").strip()
            model = request.form.get("model", "").strip()
            base_url = request.form.get("base_url", "").strip()
            try:
                import yaml
                path = BASE / "config" / "ai_providers.yaml"
                data = {}
                if path.exists():
                    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
                data.setdefault("ai", {})
                data["ai"]["active_provider"] = provider
                data["ai"].setdefault("providers", {})
                data["ai"]["providers"].setdefault(provider, {})
                p = data["ai"]["providers"][provider]
                if api_key:
                    p["api_key"] = api_key
                if model:
                    p["model"] = model
                if base_url:
                    p["base_url"] = base_url
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(yaml.safe_dump(data, allow_unicode=True, default_flow_style=False), encoding="utf-8")
                # 热更新配置
                new_cfg = _resolve_config(None)
                app.config["JHA_CONFIG"] = new_cfg
                return redirect(url_for("config_page"))
            except Exception as e:
                try:
                    ai = cfg.get_ai_config(); pcfg_fb = ai["config"]; active_fb = ai["provider"]
                except Exception:
                    pcfg_fb, active_fb = {}, "openai"
                return render_template("config.html", error=str(e), pcfg=pcfg_fb, active=active_fb)
        # GET
        try:
            ai = cfg.get_ai_config()
            pcfg = ai["config"]
            active = ai["provider"]
        except Exception:
            pcfg, active = {}, "openai"
        return render_template("config.html", pcfg=pcfg, active=active)

    @app.route("/module/<key>", methods=["GET", "POST"])
    def module(key):
        if key not in MODULE_MAP:
            return "模块不存在", 404
        mod = MODULE_MAP[key]
        # 日程管理：表单收集 + 本地存储 + .ics 导出（不走 AI）
        if key == "schedule":
            if request.method == "POST":
                item = {
                    "company": (request.form.get("company") or "").strip(),
                    "job": (request.form.get("job") or "").strip(),
                    "dt": (request.form.get("dt") or "").strip(),
                    "loc": (request.form.get("loc") or "").strip(),
                    "type": (request.form.get("type") or "").strip(),
                    "len": (request.form.get("len") or "").strip(),
                    "con": (request.form.get("con") or "").strip(),
                    "remind": request.form.getlist("remind"),
                }
                if not item["company"] or not item["dt"]:
                    return render_template("schedule.html", schedules=store.list_schedules(),
                                           error="公司和时间为必填项"), 400
                store.add_schedule(item)
                store.record_usage("schedule")
                return redirect(url_for("module", key="schedule"))
            return render_template("schedule.html", schedules=store.list_schedules())
        # 测评刷题：直接转发单文件题库，并记录使用（打卡 + 徽章）
        if key == "quiz":
            qb = BASE / "modules" / "web-app" / "quiz.html"
            if qb.exists():
                store.record_usage("quiz")
                return send_from_directory(qb.parent, "quiz.html")
            return "题库文件不存在（modules/web-app/quiz.html）", 404
        # 求职画像：6 维自评 + 跨模块聚合 + SVG 雷达
        if key == "profile":
            return _profile_route()
        # 面试记录：问答笔记 + AI 整理
        if key == "iv-rec":
            return _iv_rec_route()
        # 面试复盘：rv2 结构化 40 字段
        if key == "interview-review":
            return _review_route(mod)
        # 简历生成：表单 + 照片上传 + 模板排版预览（不走通用 result 渲染）
        if key == "resume":
            return _resume_route(mod)
        result, error, saved = None, None, False
        has_last = store.get_latest(key) is not None
        if request.method == "POST":
            cfg = app.config["JHA_CONFIG"]
            form = {f["name"]: request.form.get(f["name"], "") for f in mod["fields"]}
            result, error = _run_module(key, form, cfg)
            store.save_session(key, form, result)
            store.record_usage(key, form=form)
            store.award_master_if_needed(store.load_profile())
            saved = True
        return render_template("module_form.html", module=mod, result=result,
                               error=error, saved=saved, has_last=has_last)

    def _review_route(mod):
        """面试复盘（rv2 结构化 40 字段，对齐纯前端版的复盘 v2）。"""
        if request.method == "POST":
            f = request.form
            review = {
                "co": (f.get("co") or "").strip(), "job": (f.get("job") or "").strip(),
                "date": (f.get("date") or "").strip(), "round": (f.get("round") or "").strip(),
                "type": (f.get("type") or "").strip(), "cnt": (f.get("cnt") or "").strip(),
                "len": (f.get("len") or "").strip(), "diff": (f.get("diff") or "").strip(),
                "atm": (f.get("atm") or "").strip(), "self": (f.get("self") or "").strip(),
                "conf": (f.get("conf") or "").strip(), "memo": (f.get("memo") or "").strip(),
                "best": (f.get("best") or "").strip(), "worst": (f.get("worst") or "").strip(),
                "unexp": (f.get("unexp") or "").strip(), "tech": (f.get("tech") or "").strip(),
                "react": (f.get("react") or "").strip(), "follow": (f.get("follow") or "").strip(),
                "q": (f.get("q") or "").strip(), "body": (f.get("body") or "").strip(),
                "well": (f.get("well") or "").strip(), "bad": (f.get("bad") or "").strip(),
                "gap": (f.get("gap") or "").strip(), "comm": (f.get("comm") or "").strip(),
                "prob": (f.get("prob") or "").strip(), "next_sig": (f.get("next_sig") or "").strip(),
                "sig": (f.get("sig") or "").strip(), "time": (f.get("time") or "").strip(),
                "learn": (f.get("learn") or "").strip(), "prac": (f.get("prac") or "").strip(),
                "res": (f.get("res") or "").strip(), "followup": (f.get("followup") or "").strip(),
            }
            # 结构化报告（与纯前端版 genReviewFull 对齐）
            report = _build_review_report(review)
            store.save_session("interview-review", review, report)
            store.record_usage("interview-review", form=review)
            store.award_master_if_needed(store.load_profile())
            return render_template("review_v2.html", module=mod, review=review,
                                   review_result=report)
        return render_template("review_v2.html", module=mod)

    def _profile_route():
        """求职画像：6 维自评 + 个人信息 + 跨模块信号/时间线 + SVG 雷达。"""
        signals = store.profile_signals()
        timeline = store.profile_timeline()
        person = store.load_profile_person()
        scores = store.load_profile_scores()
        radar = radar_svg(scores, [d["label"] for d in store.PROFILE_DIMS])
        if request.method == "POST":
            cfg = app.config["JHA_CONFIG"]
            person_in = {
                "name": (request.form.get("pf_name") or "").strip(),
                "target": (request.form.get("pf_target") or "").strip(),
                "stage": (request.form.get("pf_stage") or "").strip(),
            }
            sc = {d["k"]: (request.form.get("pf_" + d["k"]) or "6") for d in store.PROFILE_DIMS}
            store.save_profile_person(person_in)
            store.save_profile_scores(sc)
            # 重新读取（save 后）
            person = store.load_profile_person()
            scores = store.load_profile_scores()
            signals = store.profile_signals()
            timeline = store.profile_timeline()
            radar = radar_svg(scores, [d["label"] for d in store.PROFILE_DIMS])
            form_for_ai = {"person": person, "scores": scores, "signals": signals, "timeline": timeline}
            result, error = _run_module("profile", form_for_ai, cfg)
            store.save_session("profile", form_for_ai, result)
            store.record_usage("profile", form={"target": person.get("target", ""), "stage": person.get("stage", "")})
            store.award_master_if_needed(store.load_profile())
            return render_template("profile.html", module=MODULE_MAP["profile"],
                                   person=person, scores=scores, signals=signals,
                                   timeline=timeline, radar=radar, result=result, error=error,
                                   saved=True, dims=store.PROFILE_DIMS)
        return render_template("profile.html", module=MODULE_MAP["profile"],
                               person=person, scores=scores, signals=signals,
                               timeline=timeline, radar=radar, saved=False, dims=store.PROFILE_DIMS)

    def _iv_rec_route():
        """面试记录：问答笔记 + 即时自评，AI 整理成亮点/改进/准备清单。"""
        if request.method == "POST":
            cfg = app.config["JHA_CONFIG"]
            form = {
                "company": (request.form.get("company") or "").strip(),
                "job": (request.form.get("job") or "").strip(),
                "round": (request.form.get("round") or "").strip(),
                "date": (request.form.get("date") or "").strip(),
                "qa": (request.form.get("qa") or "").strip(),
                "notes": (request.form.get("notes") or "").strip(),
                "self_eval": (request.form.get("self_eval") or "").strip(),
            }
            result, error = _run_module("iv-rec", form, cfg)
            store.save_session("iv-rec", form, result)
            store.record_usage("iv-rec", form=form)
            store.award_master_if_needed(store.load_profile())
            return render_template("iv_rec.html", module=MODULE_MAP["iv-rec"],
                                   result=result, error=error, saved=True, form=form)
        return render_template("iv_rec.html", module=MODULE_MAP["iv-rec"], saved=False, form={})

    def _resume_route(mod):
        """简历生成：结构化表单 + 可选照片上传 + 模板排版预览/打印。"""
        TMPL_MAP = {"经典蓝": "t-classic", "现代灰": "t-modern", "极简": "t-minimal",
                    "左栏深色（含照片栏）": "t-sidebar"}
        if request.method == "POST":
            cfg = app.config["JHA_CONFIG"]
            # 文本字段（排除照片，照片单独处理）
            form = {f["name"]: (request.form.get(f["name"], "") or "").strip()
                    for f in mod["fields"] if f["name"] != "photo"}
            template = form.get("template", "").strip()
            # 照片：保存到 data/resume_photos，转 base64 内嵌（无需额外路由）
            photo_b64 = ""
            fphoto = request.files.get("photo")
            if fphoto and fphoto.filename:
                try:
                    raw = fphoto.read()
                    if raw:
                        photo_dir = DATA_DIR / "resume_photos"
                        photo_dir.mkdir(parents=True, exist_ok=True)
                        ext = (fphoto.filename.rsplit(".", 1)[-1] or "jpg").lower()
                        if ext not in ("jpg", "jpeg", "png", "gif", "webp"):
                            ext = "jpg"
                        fname = "resume_photo_%d.%s" % (abs(hash(fphoto.filename + str(len(raw)))), ext)
                        (photo_dir / fname).write_bytes(raw)
                        import base64
                        photo_b64 = "data:image/%s;base64,%s" % (ext, base64.b64encode(raw).decode("ascii"))
                except Exception as e:  # noqa
                    photo_b64 = ""
            result, error = _run_module("resume", form, cfg)
            store.save_session("resume", form, result)
            store.record_usage("resume", form=form)
            store.award_master_if_needed(store.load_profile())
            # 选了具体模板 → 渲染排版预览页（可打印存 PDF）
            if template and template != "只要 Markdown 文本":
                tpl_cls = TMPL_MAP.get(template, "t-classic")
                header = "｜".join([x for x in [form.get("title", ""), form.get("contact", "")] if x])
                return render_template("resume_view.html",
                                       result=result, error=error,
                                       template=tpl_cls, photo=photo_b64,
                                       name=form.get("name", ""), header=header,
                                       saved=True)
            # 否则按原样输出 Markdown 文本
            return render_template("module_form.html", module=mod, result=result,
                                   error=error, saved=True, has_last=True)
        return render_template("module_form.html", module=mod, has_last=store.get_latest("resume") is not None, show_tpl_preview=True)


    @app.route("/resume-templates")
    def resume_templates():
        """简历 4 套模板示例画廊（真实渲染效果），供用户选择前预览。"""
        return render_template("resume_templates.html")

    @app.route("/history")
    def history():
        groups = []
        for m in MODULES:
            if m["key"] == "quiz":
                continue
            sess = store.list_sessions(m["key"], limit=20)
            if sess:
                groups.append({"key": m["key"], "name": m["name"], "icon": m["icon"], "sessions": sess})
        return render_template("history.html", groups=groups)

    @app.route("/session/<module>/<ts>")
    def view_session(module, ts):
        s = store.get_session(module, ts)
        if not s:
            return "记录不存在", 404
        mod = MODULE_MAP.get(module)
        return render_template("session.html", s=s, module=mod,
                               module_name=store.MODULE_NAMES.get(module, module))

    @app.route("/api/last/<module>")
    def api_last(module):
        s = store.get_latest(module)
        if not s:
            return jsonify({"ok": False})
        return jsonify({"ok": True, "ts": s["ts"], "form": s.get("form", {})})

    @app.route("/schedule/ics/<int:idx>")
    def schedule_ics(idx):
        item = store.get_schedule(idx)
        if not item:
            return "日程不存在", 404
        ics = store.build_ics(item)
        fname = "interview_%s.ics" % (item.get("company") or "event")
        return Response(
            ics, mimetype="text/calendar",
            headers={"Content-Disposition": "attachment; filename=%s" % fname},
        )

    @app.route("/schedule/delete/<int:idx>")
    def schedule_delete(idx):
        store.delete_schedule(idx)
        return redirect(url_for("module", key="schedule"))

    return app
