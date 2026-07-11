#!/usr/bin/env python3
"""AI考证复习规划师 - 核心数据管理脚本 (<150行)"""
import json, sys, os
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path(os.getenv("STUDY_DATA_DIR", Path(__file__).parent.parent.parent / "data"))

def load_data(exam_name: str) -> dict:
    fpath = DATA_DIR / f"{exam_name}.json"
    return json.loads(fpath.read_text(encoding="utf-8")) if fpath.exists() else None

def save_data(exam_name: str, data: dict):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / f"{exam_name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def init_exam(exam_name: str, topics: list[str], days_left: int, daily_hours: float) -> dict:
    data = {
        "exam_name": exam_name, "created_at": datetime.now().isoformat(),
        "exam_date": (datetime.now() + timedelta(days=days_left)).strftime("%Y-%m-%d"),
        "days_left": days_left, "daily_hours": daily_hours,
        "topics": {t: {"mastery": 0.0, "weight": 1.0, "study_count": 0, "quiz_scores": []} for t in topics},
        "history": [], "streak": 0
    }
    save_data(exam_name, data)
    return data

def calc_priority(topic_name: str, topic: dict, days_left: int) -> float:
    urgency = max(0.1, 1.0 - (days_left / 90))
    mastery_gap = 1.0 - topic["mastery"]
    return round(mastery_gap * topic["weight"] * (1 + urgency), 3)

def generate_daily_plan(exam_name: str) -> dict:
    data = load_data(exam_name)
    if not data:
        return {"error": f"考试 '{exam_name}' 未找到，请先 init"}
    hours, topics, days_left = data["daily_hours"], data["topics"], data["days_left"]
    scored = [(n, i, calc_priority(n, i, days_left)) for n, i in topics.items()]
    scored.sort(key=lambda x: -x[2])
    total_p = sum(s[2] for s in scored) or 1
    plan = {"date": datetime.now().strftime("%Y-%m-%d"), "total_hours": hours, "tasks": []}
    for name, info, p in scored:
        alloc = round(hours * (p / total_p), 1)
        if alloc < 0.2:
            continue
        plan["tasks"].append({"topic": name, "hours": alloc, "mastery": info["mastery"],
                              "priority": p, "study_count": info["study_count"]})
    return plan

def record_quiz(exam_name: str, topic: str, score: float, total: int = 10) -> dict:
    data = load_data(exam_name)
    if not data:
        return {"error": f"考试 '{exam_name}' 未找到"}
    if topic not in data["topics"]:
        return {"error": f"知识点 '{topic}' 不存在"}
    t = data["topics"][topic]
    ratio = min(1.0, score / total) if total > 0 else 0
    t["mastery"] = round(0.3 * ratio + 0.7 * t["mastery"], 3)  # EMA: 新成绩权重30%
    t["study_count"] += 1
    t["quiz_scores"].append({"date": datetime.now().strftime("%Y-%m-%d"), "score": score, "total": total})
    data["history"].append({"date": datetime.now().strftime("%Y-%m-%d"), "action": "quiz",
                            "topic": topic, "score": score, "total": total, "mastery_after": t["mastery"]})
    save_data(exam_name, data)
    return {"topic": topic, "new_mastery": t["mastery"], "ratio": round(ratio, 2), "study_count": t["study_count"]}

def get_status(exam_name: str) -> dict:
    data = load_data(exam_name)
    if not data:
        return {"error": f"考试 '{exam_name}' 未找到"}
    topics = data["topics"]
    avg_m = round(sum(t["mastery"] for t in topics.values()) / len(topics), 3) if topics else 0
    weak = sorted(topics.items(), key=lambda x: x[1]["mastery"])[:3]
    strong = sorted(topics.items(), key=lambda x: -x[1]["mastery"])[:3]
    return {"exam_name": data["exam_name"], "days_left": data["days_left"],
            "exam_date": data["exam_date"], "daily_hours": data["daily_hours"],
            "avg_mastery": avg_m, "total_topics": len(topics),
            "weakest": [(n, t["mastery"]) for n, t in weak],
            "strongest": [(n, t["mastery"]) for n, t in strong],
            "total_quizzes": len(data["history"])}

def update_weights(exam_name: str, weights: dict) -> dict:
    data = load_data(exam_name)
    if not data:
        return {"error": f"考试 '{exam_name}' 未找到"}
    updated = []
    for n, w in weights.items():
        if n in data["topics"]:
            data["topics"][n]["weight"] = w
            updated.append(n)
    save_data(exam_name, data)
    return {"updated": updated}

def cli():
    if len(sys.argv) < 2:
        print("用法: study_planner.py <command> [args]\n命令: init, plan, quiz, status, weights")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "init":
        print(json.dumps(init_exam(sys.argv[2], sys.argv[3].split(","), int(sys.argv[4]), float(sys.argv[5])), ensure_ascii=False, indent=2))
    elif cmd == "plan":
        print(json.dumps(generate_daily_plan(sys.argv[2]), ensure_ascii=False, indent=2))
    elif cmd == "quiz":
        print(json.dumps(record_quiz(sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 10), ensure_ascii=False, indent=2))
    elif cmd == "status":
        print(json.dumps(get_status(sys.argv[2]), ensure_ascii=False, indent=2))
    elif cmd == "weights":
        print(json.dumps(update_weights(sys.argv[2], json.loads(sys.argv[3])), ensure_ascii=False, indent=2))
    else:
        print(f"未知命令: {cmd}"); sys.exit(1)

if __name__ == "__main__":
    cli()
