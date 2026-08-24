"""
记忆 / 档案存储层 (Memory & Profile Store)

让 Web 模式「越用越好用」：
  - 每次模块产出都存档到 data/sessions/<module>/<timestamp>.json
  - 跨模块攒成一份「求职档案」data/profile.json（身份事实、徽章、连续打卡天数）
  - 计算「求职力」分数与等级，驱动首页仪表盘与成就系统
  - 构建「过往记忆上下文」注入 AI 提示词，让后续建议与历史保持连贯

所有数据都落在 data/ 下，该目录在发布包中被排除，属于收包人本地运行时数据。
"""

import json
from datetime import datetime, date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data"
SESSIONS_DIR = DATA_DIR / "sessions"
PROFILE_PATH = DATA_DIR / "profile.json"
SCHEDULE_PATH = DATA_DIR / "schedule.json"

MODULE_NAMES = {
    "career": "职业规划", "resume": "简历生成", "jd": "JD分析",
    "interview-sim": "面试模拟", "interview-review": "面试复盘",
    "schedule": "日程管理", "company": "公司评价", "decision": "辅助抉择",
    "offer": "Offer比较", "quiz": "测评刷题", "profile": "求职画像",
    "iv-rec": "面试记录",
}

# 成就徽章定义
BADGES = {
    "career":          {"icon": "🧭", "name": "生涯规划师", "desc": "完成首次职业规划"},
    "resume":          {"icon": "📄", "name": "简历匠人",   "desc": "生成首份简历"},
    "jd":              {"icon": "🔍", "name": "JD 解码者",  "desc": "完成首次 JD 分析"},
    "interview-sim":   {"icon": "🎤", "name": "模拟面试官", "desc": "完成首次面试模拟"},
    "interview-review":{"icon": "📝", "name": "复盘达人",   "desc": "完成首次面试复盘"},
    "schedule":        {"icon": "📅", "name": "行程管家",   "desc": "记录首次面试日程"},
    "company":         {"icon": "🏢", "name": "情报官",     "desc": "完成首次公司评价"},
    "decision":        {"icon": "🤔", "name": "抉择师",     "desc": "完成首次辅助抉择"},
    "offer":           {"icon": "⚖️", "name": "决策官",     "desc": "完成首次 Offer 比较"},
    "quiz":            {"icon": "🧠", "name": "刷题狂人",   "desc": "完成首次测评刷题"},
    "profile":         {"icon": "📊", "name": "画像师",     "desc": "生成首次求职画像"},
    "iv-rec":          {"icon": "🎙️", "name": "记录官",     "desc": "完成首次面试记录"},
    "all7":            {"icon": "🏆", "name": "全流程通关", "desc": "全部模块都用过"},
    "streak3":         {"icon": "🔥", "name": "三日打卡",   "desc": "连续 3 天使用"},
    "master":          {"icon": "💎", "name": "求职大师",   "desc": "求职力达到 80"},
}

# 从表单里抽取可沉淀的身份事实
FACT_EXTRACTORS = {
    "resume": lambda f: {k: (f.get(k) or "").strip() for k in ("name", "title", "city", "years")
                         if (f.get(k) or "").strip()},
    "career": lambda f: {
        "current_role": (f.get("current_role") or "").strip(),
        "career_goal": ((f.get("ideal_day") or "").strip()[:120]),
        "city_pref": (f.get("city_pref") or "").strip(),
    },
    "offer": lambda f: {
        "offer_notes": " / ".join((f.get(f"o{i}_tag") or "").strip() for i in (1, 2, 3)
                                  if (f.get(f"o{i}_tag") or "").strip())[:120],
    },
    "company": lambda f: {
        "company_interest": (f.get("co_name") or "").strip()[:120],
    },
    "profile": lambda f: {
        "target": (f.get("target") or "").strip()[:120],
        "stage": (f.get("stage") or "").strip()[:60],
    },
    "decision": lambda f: {
        "decision_context": (f.get("dc_question") or "").strip()[:120],
    },
}


def _today() -> str:
    return date.today().isoformat()


def _now_iso() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


# ---------------------------------------------------------------------------
# 会话存档
# ---------------------------------------------------------------------------
def save_session(module, form, result, model_info=None):
    """保存一次模块产出。返回文件路径。"""
    d = SESSIONS_DIR / module
    d.mkdir(parents=True, exist_ok=True)
    rec = {
        "ts": _now_iso(),
        "module": module,
        "form": form,
        "result": result if isinstance(result, str) else str(result),
        "model": model_info or {},
    }
    path = d / f"{rec['ts']}.json"
    path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def list_sessions(module, limit=50):
    d = SESSIONS_DIR / module
    if not d.exists():
        return []
    out = []
    for f in sorted(d.glob("*.json"), reverse=True)[:limit]:
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except Exception:
            pass
    return out


def get_latest(module):
    s = list_sessions(module, limit=1)
    return s[0] if s else None


def get_session(module, ts):
    p = SESSIONS_DIR / module / f"{ts}.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return None


# ---------------------------------------------------------------------------
# 档案（跨模块沉淀）
# ---------------------------------------------------------------------------
def load_profile():
    if PROFILE_PATH.exists():
        try:
            p = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
            p.setdefault("facts", {})
            p.setdefault("badges", [])
            p.setdefault("modules_used", [])
            p.setdefault("quiz", {"best": 0, "last": 0, "done": 0})
            p.setdefault("streak", {"days": 1, "last": None})
            p.setdefault("activity", [])
            return p
        except Exception:
            pass
    return {
        "facts": {}, "badges": [], "modules_used": [], "quiz": {"best": 0, "last": 0, "done": 0},
        "streak": {"days": 1, "last": None}, "activity": [], "created": _now_iso(),
    }


def save_profile(p):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROFILE_PATH.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")


def record_usage(module, form=None, quiz_score=None, quiz_total=None):
    """记录一次使用：更新档案、徽章、连续打卡、动态。"""
    p = load_profile()
    p["modules_used"].append({"module": module, "ts": _now_iso()})

    # 沉淀身份事实
    if form and module in FACT_EXTRACTORS:
        extracted = FACT_EXTRACTORS[module](form)
        for k, v in extracted.items():
            if v:
                p["facts"][k] = v

    # 模块徽章
    if module in BADGES and module not in p["badges"]:
        p["badges"].append(module)

    # 测评分数
    if quiz_score is not None and quiz_total:
        q = p["quiz"]
        ratio = round(quiz_score / quiz_total * 100)
        q["last"] = ratio
        q["best"] = max(q["best"], ratio)
        q["done"] += 1
        if "quiz" not in p["badges"]:
            p["badges"].append("quiz")

    # 全流程通关
    used_set = {m["module"] for m in p["modules_used"]}
    if len(used_set & set(MODULE_NAMES)) >= len(MODULE_NAMES) and "all7" not in p["badges"]:
        p["badges"].append("all7")

    # 连续打卡
    today = _today()
    s = p["streak"]
    if s["last"] != today:
        yest = (date.today().toordinal() - 1)
        if s["last"] == date.fromordinal(yest).isoformat():
            s["days"] += 1
        else:
            s["days"] = 1
        s["last"] = today
    if s["days"] >= 3 and "streak3" not in p["badges"]:
        p["badges"].append("streak3")

    # 动态时间线（最近 12 条）
    label = MODULE_NAMES.get(module, module)
    p["activity"].insert(0, {"module": module, "label": label, "ts": _now_iso(),
                             "score": (quiz_score if quiz_score is not None else None)})
    p["activity"] = p["activity"][:12]

    save_profile(p)
    # 返回新解锁的徽章（用于提示）
    return p


def award_master_if_needed(p):
    """求职力达到 80 时解锁「求职大师」徽章。"""
    if power_score(p) >= 80 and "master" not in p["badges"]:
        p["badges"].append("master")
        save_profile(p)
    return p


# ---------------------------------------------------------------------------
# 求职力 / 等级
# ---------------------------------------------------------------------------
def power_score(p=None):
    if p is None:
        p = load_profile()
    used = {m["module"] for m in p["modules_used"]}
    m = len(used & set(MODULE_NAMES))
    q = p.get("quiz", {}).get("best", 0)
    reviews = sum(1 for a in p["activity"] if a["module"] == "interview-review")
    score = m * 11 + (q // 5) + reviews * 2
    return min(100, score)


def level_info(p=None):
    score = power_score(p)
    level = min(5, score // 20 + 1)
    titles = {1: "求职萌新", 2: "求职探索者", 3: "求职进阶者", 4: "求职达人", 5: "求职大师"}
    return {"score": score, "level": level, "title": titles[level],
            "next": min(100, level * 20), "progress": score - (level - 1) * 20,
            "need": (level * 20) - score}


# ---------------------------------------------------------------------------
# 过往记忆上下文（注入 AI 提示词）
# ---------------------------------------------------------------------------
def build_memory_context(current_module, max_items=6, max_len=1100):
    """汇总其他模块的近期记录，作为 AI 提示词里的「用户过往摘要」。"""
    blocks = []
    seen = 0
    for module in MODULE_NAMES:
        if module == current_module:
            continue
        for s in list_sessions(module, limit=3):
            form = s.get("form", {}) or {}
            result = s.get("result", "") or ""
            facts = []
            if module == "career":
                if form.get("current_role"): facts.append(f"当前身份：{form['current_role']}")
                if form.get("ideal_day"): facts.append(f"理想生活：{form['ideal_day'][:60]}")
            elif module == "resume":
                if form.get("name"): facts.append(f"姓名：{form['name']}")
                if form.get("title"): facts.append(f"目标岗位：{form['title']}")
                if form.get("city"): facts.append(f"意向城市：{form['city']}")
            elif module == "offer":
                tags = [form.get(f"o{i}_tag") for i in (1, 2, 3) if form.get(f"o{i}_tag")]
                if tags: facts.append("比较过的 Offer：" + " / ".join(tags))
            elif module == "interview-review":
                bi = form.get("basic_info", {})
                if bi.get("company"): facts.append(f"复盘公司：{bi.get('company')} {bi.get('position','')}")
            elif module == "company":
                if form.get("co_name"): facts.append(f"关注公司：{form['co_name']}")
            elif module == "decision":
                if form.get("dc_question"): facts.append(f"正在抉择：{form['dc_question'][:80]}")
            if not facts:
                continue
            excerpt = " ".join(result.split())[:160]
            ts = s.get("ts", "")
            pretty = f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}" if len(ts) >= 8 else ts
            block = f"· [{MODULE_NAMES.get(module, module)} {pretty}] " + "；".join(facts)
            if excerpt:
                block += f" ｜ 上次结论摘要：{excerpt}"
            blocks.append(block)
            seen += 1
            if seen >= max_items:
                break
        if seen >= max_items:
            break
    if not blocks:
        return ""
    ctx = "以下是该用户在本系统过往模块中的记录摘要，请在本次建议中保持连贯、引用相关结论，避免重复询问已知信息：\n" + "\n".join(blocks)
    if len(ctx) > max_len:
        ctx = ctx[:max_len] + "…"
    return ctx


# ---------------------------------------------------------------------------
# 求职画像（profile）：6 维自评 + 个人信息 + 跨模块信号/时间线聚合
# ---------------------------------------------------------------------------
# 6 个画像维度（与纯前端版保持一致，便于两边对齐）
PROFILE_DIMS = [
    {"k": "skill", "label": "硬技能匹配",     "hint": "与目标岗位的硬性技能/项目经验匹配度"},
    {"k": "comm",  "label": "表达沟通",       "hint": "面试中把想法说清楚、结构化表达的能力"},
    {"k": "prep",  "label": "面试准备度",     "hint": "对岗位/公司/常见题的准备充分程度"},
    {"k": "char",  "label": "性格匹配",       "hint": "与岗位所需特质的契合（抗压/主动/协作）"},
    {"k": "refl",  "label": "自我认知反思",   "hint": "复盘、发现盲区、持续改进的意识"},
    {"k": "stab",  "label": "稳定性规划清晰", "hint": "职业方向清晰、规划稳定、长期意愿"},
]

_DEFAULT_SCORES = {d["k"]: 6 for d in PROFILE_DIMS}


def save_profile_person(person):
    """保存画像对象（姓名/目标岗位/阶段）。"""
    p = load_profile()
    p["pf_person"] = {
        "name": (person.get("name") or "").strip(),
        "target": (person.get("target") or "").strip(),
        "stage": (person.get("stage") or "").strip(),
    }
    save_profile(p)
    return p["pf_person"]


def load_profile_person():
    p = load_profile()
    return p.get("pf_person", {}) or {}


def save_profile_scores(scores):
    """保存 6 维自评（1-10）。"""
    p = load_profile()
    sc = {d["k"]: max(1, min(10, int(scores.get(d["k"], 6) or 6))) for d in PROFILE_DIMS}
    p["pf_scores"] = sc
    p.setdefault("badges", [])
    if "profile" not in p["badges"]:
        p["badges"].append("profile")
    save_profile(p)
    return sc


def load_profile_scores():
    p = load_profile()
    return p.get("pf_scores", {}) or {}


def profile_signals():
    """统计跨模块使用痕迹（对齐纯前端版的 jh_sig_*）。"""
    counts = {}
    for m in ("interview-review", "jd", "resume", "career", "interview-sim",
              "profile", "iv-rec", "offer", "decision", "company"):
        counts[m] = len(list_sessions(m, limit=100000))
    return counts


def profile_timeline(limit=50):
    """把面试模拟 / 复盘记录串成「面试成长时间线」。"""
    items = []
    for s in list_sessions("interview-sim", limit=limit):
        f = s.get("form", {}) or {}
        items.append({
            "ts": s.get("ts", ""), "kind": "🎤 模拟",
            "round": (f.get("interview_type") or "").strip(),
            "company": (f.get("position") or "").strip(), "job": "", "self": None,
        })
    for s in list_sessions("interview-review", limit=limit):
        f = s.get("form", {}) or {}
        bi = f.get("basic_info", {}) if isinstance(f.get("basic_info"), dict) else {}
        co = (f.get("co") or f.get("co_name") or bi.get("company") or "").strip()
        job = (f.get("job") or bi.get("position") or "").strip()
        rnd = (f.get("round") or bi.get("round") or "").strip()
        self_v = f.get("self") or bi.get("self")
        items.append({
            "ts": s.get("ts", ""), "kind": "📝 复盘",
            "round": rnd, "company": co, "job": job,
            "self": (int(self_v) if str(self_v).strip().isdigit() else None),
        })
    items.sort(key=lambda x: x["ts"])
    return items


# ---------------------------------------------------------------------------
# 日程管理（面试安排 / 提醒 / .ics 日历导出）
# ---------------------------------------------------------------------------
# 提醒触发映射：value -> (iCalendar TRIGGER, 提前毫秒数)，用于生成 VALARM
_REMIND_MAP = {
    "1d":  ("-P1D",   86400000),
    "2h":  ("-PT2H",  7200000),
    "30m": ("-PT30M", 1800000),
}


def _load_schedule_list():
    if SCHEDULE_PATH.exists():
        try:
            return json.loads(SCHEDULE_PATH.read_text(encoding="utf-8")) or []
        except Exception:
            pass
    return []


def _save_schedule_list(items):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SCHEDULE_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def add_schedule(item):
    """追加一条面试日程，返回其索引。"""
    items = _load_schedule_list()
    item = dict(item)
    item.setdefault("created", _now_iso())
    item["id"] = len(items)
    items.append(item)
    _save_schedule_list(items)
    return item["id"]


def list_schedules():
    return _load_schedule_list()


def get_schedule(idx):
    items = _load_schedule_list()
    for it in items:
        if it.get("id") == idx:
            return it
    return None


def delete_schedule(idx):
    items = [it for it in _load_schedule_list() if it.get("id") != idx]
    _save_schedule_list(items)


def _pad(n):
    return str(n) if n >= 10 else "0" + str(n)


def _ics_dt(s):
    """将 'YYYY-MM-DDTHH:MM' 转成 iCalendar 基本格式 'YYYYMMDDTHHMMSS'。"""
    s = (s or "").replace("/", "-").replace(" ", "T")
    s = s.replace("-", "").replace(":", "")
    if len(s) == 11:  # YYYYMMDDTHHMM -> 补秒
        s += "00"
    if len(s) == 8:   # 只有日期
        s += "T000000"
    return s


def build_ics(item):
    """根据一条日程生成 iCalendar (.ics) 文本，含提前提醒 VALARM。"""
    dt = (item.get("dt") or "").strip()
    start = _ics_dt(dt)
    try:
        d = datetime.strptime(dt.replace("T", " "), "%Y-%m-%d %H:%M")
    except Exception:
        d = datetime.now()
    try:
        length = int((item.get("len") or "60").strip() or 60)
    except Exception:
        length = 60
    end = d + __import__("datetime").timedelta(minutes=length)
    end_s = end.strftime("%Y%m%dT%H%M%S")
    remind = item.get("remind") or ["30m"]
    alarms = []
    for r in remind:
        trig = _REMIND_MAP.get(r, ("-PT30M", 1800000))[0]
        alarms.append(
            "BEGIN:VALARM\nTRIGGER:%s\nACTION:DISPLAY\nDESCRIPTION:面试提醒 %s\nEND:VALARM"
            % (trig, item.get("company", "面试"))
        )
    alarms_s = "\n".join(alarms)
    summary = "面试 %s %s" % (item.get("company", ""), item.get("job", ""))
    location = item.get("loc", "") or ""
    desc = "类型:%s 联系人:%s" % (item.get("type", ""), item.get("con", ""))
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    return (
        "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//JobHuntingAssistant//CN\n"
        "BEGIN:VEVENT\nUID:%s@jobhelper\nDTSTAMP:%s\nDTSTART:%s\nDTEND:%s\n"
        "SUMMARY:%s\nLOCATION:%s\nDESCRIPTION:%s\n%s\nEND:VEVENT\nEND:VCALENDAR"
        % (item.get("id", "x"), stamp, start, end_s, summary, location, desc, alarms_s)
    )
