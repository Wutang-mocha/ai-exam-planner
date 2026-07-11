#!/usr/bin/env python3
"""AI考研院校推荐器 — 根据用户画像推荐冲刺/稳妥/保底院校 (<100行)"""
import json, sys, os
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "references" / "school_database.json"

def load_db() -> list[dict]:
    data = json.loads(DB_PATH.read_text(encoding="utf-8"))
    return data["schools"]

def recommend(schools: list[dict], target_tier: str, region: str = None,
              exam_type: str = None, max_score: int = None, min_score: int = None) -> dict:
    """筛选并推荐院校"""
    filtered = schools
    if region and region != "不限":
        filtered = [s for s in filtered if s["region"] == region or s["province"] == region]
    if exam_type:
        filtered = [s for s in filtered if s["exam_type"] == exam_type]
    if max_score:
        filtered = [s for s in filtered if s["score_line_2025"] <= max_score]
    if min_score:
        filtered = [s for s in filtered if s["score_line_2025"] >= min_score]

    tier_order = {"S": 0, "A": 1, "B": 2, "C": 3, "D": 4}
    tier_idx = tier_order.get(target_tier, 2)

    # 冲刺最多高1-2档，保底低1档，避免推荐不切实际的院校
    sprint_max = max(0, tier_idx - 2)  # 冲刺不超过高2档
    safe_min = min(4, tier_idx + 1)    # 保底低1档

    result = {
        "冲刺院校": [s for s in filtered if sprint_max <= tier_order.get(s["tier"], 5) < tier_idx],
        "目标院校": [s for s in filtered if s["tier"] == target_tier],
        "保底院校": [s for s in filtered if safe_min <= tier_order.get(s["tier"], 5)],
    }
    for k in result:
        result[k] = sorted(result[k], key=lambda x: -x["difficulty"])[:5]
        for s in result[k]:
            s["报录比"] = f"{s['apply_2025']}:{s['enroll_2025']}" if s['enroll_2025'] else "未知"
            s["竞争指数"] = "🔥" * min(5, s["difficulty"] // 2) + ("⚡" if s["difficulty"] >= 8 else "")
    return result

def profile_summary(profile: dict) -> dict:
    """根据用户画像生成综合评估"""
    base_score = profile.get("estimated_score", 320)
    tier_map = [(380, "S"), (350, "A"), (320, "B"), (290, "C"), (0, "D")]
    target_tier = next(t for score, t in tier_map if base_score >= score)
    margin = base_score - 300  # 超过国家线的分数

    assessment = {
        "预估水平": f"{base_score}分 → {target_tier}档",
        "超国家线": f"+{margin}分",
        "建议目标": "",
        "风险提示": []
    }
    if margin < 30:
        assessment["建议目标"] = "建议以C/D档为主，B档冲刺"
        assessment["风险提示"].append("基础偏弱，建议缩小目标范围，专注2-3所院校")
    elif margin < 60:
        assessment["建议目标"] = "建议以B档为主，A档冲刺"
        assessment["风险提示"].append("中等水平，B档985和强211是合理区间")
    else:
        assessment["建议目标"] = "建议以A档为主，S档冲刺"
        assessment["风险提示"].append("基础扎实，可以冲强势985")

    return {"target_tier": target_tier, "assessment": assessment}

def cli():
    if len(sys.argv) < 2:
        print("用法: school_recommender.py <command> [args]")
        print("命令: list, recommend, assess")
        sys.exit(1)
    cmd = sys.argv[1]
    schools = load_db()
    if cmd == "list":
        region = sys.argv[2] if len(sys.argv) > 2 else None
        filtered = [s for s in schools if not region or s["region"] == region or s["province"] == region]
        out = [{"name": s["name"], "tier": s["tier"], "score": s["score_line_2025"],
                "exam": s["exam_type"], "region": s["region"]} for s in filtered]
        print(json.dumps(out, ensure_ascii=False, indent=2))
    elif cmd == "recommend":
        profile = json.loads(sys.argv[2])
        region = profile.get("region")
        exam_type = profile.get("exam_type")
        rec = recommend(schools, profile["target_tier"], region, exam_type)
        assess = profile_summary(profile)
        print(json.dumps({"评估": assess["assessment"], "推荐": {k: [{"name": s["name"], "tier": s["tier"],
                "score": s["score_line_2025"], "exam": s["exam_type"], "报录比": s["报录比"],
                "notes": s["notes"]} for s in v] for k, v in rec.items()}}, ensure_ascii=False, indent=2))
    elif cmd == "assess":
        profile = json.loads(sys.argv[2])
        assess = profile_summary(profile)
        print(json.dumps(assess, ensure_ascii=False, indent=2))
    else:
        print(f"未知命令: {cmd}"); sys.exit(1)

if __name__ == "__main__":
    cli()
