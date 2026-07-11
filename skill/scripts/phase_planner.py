#!/usr/bin/env python3
"""AI考证复习规划师 — 分阶段规划模块
将备考周期拆分为 基础→强化→冲刺 三阶段，每阶段有明确目标和里程碑。
避免"170天一张表"的扁平感，给用户清晰的阶段感。
"""
import json, sys, os
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(os.getenv("STUDY_DATA_DIR", Path(__file__).parent.parent.parent / "data"))

def load_data(exam_name: str) -> dict:
    fpath = DATA_DIR / f"{exam_name}.json"
    return json.loads(fpath.read_text(encoding="utf-8")) if fpath.exists() else None

def generate_phases(exam_name: str) -> dict:
    """根据总天数自动划分三阶段，生成各阶段目标和周计划"""
    data = load_data(exam_name)
    if not data:
        return {"error": f"考试 '{exam_name}' 未找到，请先 init"}

    total_days = data["days_left"]
    daily_hours = data["daily_hours"]
    topics = data["topics"]
    is_kaoyan = "政治" in topics or "数学一" in topics

    # 阶段划分（根据总天数自适应）
    if total_days <= 30:
        phases = [("冲刺期", total_days)]
    elif total_days <= 90:
        p1 = int(total_days * 0.5)
        phases = [("强化期", p1), ("冲刺期", total_days - p1)]
    else:
        p1, p2 = int(total_days * 0.45), int(total_days * 0.35)
        phases = [("基础期", p1), ("强化期", p2), ("冲刺期", total_days - p1 - p2)]

    start = datetime.now()
    result = {"exam": exam_name, "total_days": total_days, "daily_hours": daily_hours,
              "generated_at": start.strftime("%Y-%m-%d"), "phases": []}

    for i, (name, days) in enumerate(phases):
        end = start + timedelta(days=days)
        phase = {
            "phase": name, "start": start.strftime("%Y-%m-%d"),
            "end": end.strftime("%Y-%m-%d"), "days": days,
            "weeks": max(1, days // 7),
            "goals": _phase_goals(name, topics, is_kaoyan),
            "strategy": _phase_strategy(name, is_kaoyan),
            "milestones": _phase_milestones(name, topics, is_kaoyan, days),
            "time_allocation": _time_alloc(name, topics, daily_hours, is_kaoyan)
        }
        result["phases"].append(phase)
        start = end

    # 生成第1周详细计划
    result["week1_plan"] = _generate_week(result["phases"][0], topics, daily_hours, is_kaoyan)
    return result

def _phase_goals(phase: str, topics: dict, is_kaoyan: bool) -> list[str]:
    goals_map = {
        "基础期": [
            "完成所有科目一轮基础学习",
            "建立知识框架，理解核心概念",
            "数学/专业课教材过一遍，课后题做完",
            "英语单词第一轮背完"
        ],
        "强化期": [
            "完成二轮复习，重点攻克薄弱环节",
            "大量刷题（数学1000题+专业课真题）",
            "英语真题阅读精做",
            "政治开始基础课（考研场景）"
        ],
        "冲刺期": [
            "全真模拟3次以上，适应考试节奏",
            "错题回顾，查漏补缺",
            "政治突击背诵（肖四肖八）",
            "各科调整到应试状态"
        ]
    }
    return goals_map.get(phase, ["持续学习，保持节奏"])

def _phase_strategy(phase: str, is_kaoyan: bool) -> str:
    strategies = {
        "基础期": "以理解为主，不求速度求扎实。每天先看教材/视频，再做配套练习。不理解的概念必须当天搞懂。",
        "强化期": "以刷题为主，做题→看解析→整理错题→回顾知识点，形成闭环。每天保证一定的做题量。",
        "冲刺期": "以模考和查漏为主。每周至少一次全真模拟，严格计时。错题本反复看，政治集中突击。"
    }
    return strategies.get(phase, "按计划推进")

def _phase_milestones(phase: str, topics: dict, is_kaoyan: bool, days: int) -> list[str]:
    weeks = max(1, days // 7)
    if phase == "基础期":
        m = [f"第{weeks//3}周：完成数学/专业课教材第一遍",
             f"第{weeks*2//3}周：英语单词第一轮完成",
             f"第{weeks}周：所有科目基础概念掌握度≥0.3"]
        if is_kaoyan:
            m.append(f"第{weeks}周：数学基础习题完成60%")
    elif phase == "强化期":
        m = [f"第{weeks//3}周：数学强化题完成50%",
             f"第{weeks*2//3}周：408真题选择题正确率≥60%",
             f"第{weeks}周：英语真题阅读每篇错≤2个"]
        if is_kaoyan:
            m.append(f"第{weeks}周：政治1000题完成一轮")
    else:
        m = [f"第{weeks//2}周：完成第一次全真模拟",
             f"第{weeks}周：模拟分数达到目标分数线",
             "考前1周：只看错题和笔记，不做新题"]
        if is_kaoyan:
            m.append("考前2周：肖四肖八大题全部背完")
    return m

def _time_alloc(phase: str, topics: dict, daily_hours: float, is_kaoyan: bool) -> dict:
    """根据阶段自动分配各科时间"""
    alloc = {}
    kaoyan_order = ["数学一", "数据结构", "计算机组成原理", "操作系统",
                    "计算机网络", "英语一", "政治"]
    general_order = sorted(topics.keys(), key=lambda t: -topics[t].get("weight", 1.0))
    order = kaoyan_order if is_kaoyan else general_order
    valid = [t for t in order if t in topics]

    if phase == "基础期":
        ratios = {"数学一": 0.30, "数据结构": 0.18, "计算机组成原理": 0.15,
                  "操作系统": 0.12, "计算机网络": 0.08, "英语一": 0.15, "政治": 0.02}
    elif phase == "强化期":
        ratios = {"数学一": 0.28, "数据结构": 0.17, "计算机组成原理": 0.14,
                  "操作系统": 0.11, "计算机网络": 0.08, "英语一": 0.12, "政治": 0.10}
    else:  # 冲刺期
        ratios = {"数学一": 0.25, "数据结构": 0.12, "计算机组成原理": 0.10,
                  "操作系统": 0.08, "计算机网络": 0.05, "英语一": 0.10, "政治": 0.30}

    for t in valid:
        r = ratios.get(t, round(1.0 / len(valid), 2))
        alloc[t] = round(daily_hours * r, 1)
    return alloc

def _generate_week(phase: dict, topics: dict, daily_hours: float, is_kaoyan: bool) -> dict:
    """生成第1周详细计划"""
    alloc = phase["time_allocation"]
    days_of_week = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    week = {"phase": phase["phase"], "hours_per_day": daily_hours, "days": {}}
    topic_list = [t for t in alloc if alloc[t] >= 0.2]

    for day in days_of_week:
        tasks = []
        if day == "周六" or day == "周日":
            # 周末：做模拟/整理错题
            tasks.append({"topic": "模拟测试/错题整理", "hours": daily_hours,
                          "note": "做一套完整试卷或整理本周错题"})
        else:
            remaining = daily_hours
            for t in topic_list:
                h = min(alloc.get(t, 0), remaining)
                if h >= 0.2:
                    tasks.append({"topic": t, "hours": h})
                    remaining -= h
                if remaining < 0.2:
                    break
        week["days"][day] = tasks
    return week

def cli():
    if len(sys.argv) < 3:
        print("用法: phase_planner.py <command> <exam_name>\n命令: generate")
        sys.exit(1)
    if sys.argv[1] == "generate":
        r = generate_phases(sys.argv[2])
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"未知命令: {sys.argv[1]}"); sys.exit(1)

if __name__ == "__main__":
    cli()
