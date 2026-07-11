#!/usr/bin/env python3
"""AI考证复习规划师 — 摸底诊断模块
通过一次综合测试，建立各科目的初始掌握度基线，避免"全0"的无效起点。
AI出题 + 判分，脚本负责计算初始掌握度并写入主数据。
"""
import json, sys, os
from pathlib import Path
from datetime import datetime

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR))
from importlib import import_module

DATA_DIR = Path(os.getenv("STUDY_DATA_DIR", Path(__file__).parent.parent.parent / "data"))

def load_data(exam_name: str) -> dict:
    fpath = DATA_DIR / f"{exam_name}.json"
    return json.loads(fpath.read_text(encoding="utf-8")) if fpath.exists() else None

def save_data(exam_name: str, data: dict):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / f"{exam_name}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def generate_diagnostic(exam_name: str) -> dict:
    """生成摸底测试结构：每个科目5题，标注考察维度"""
    data = load_data(exam_name)
    if not data:
        return {"error": f"考试 '{exam_name}' 未找到，请先 init"}
    topics = list(data["topics"].keys())
    # 考研7科 → 每科5题，每题2分，总分10分
    # 四级4科 → 每科5题，每题2分，总分10分
    plan = {
        "exam": exam_name,
        "generated_at": datetime.now().isoformat(),
        "total_topics": len(topics),
        "questions_per_topic": 5,
        "total_questions": len(topics) * 5,
        "scoring": "每题2分，满分10分/科",
        "topics": {}
    }
    difficulty_map = {
        "数据结构": ["基础概念", "算法复杂度", "线性表操作", "树与二叉树", "排序算法"],
        "计算机组成原理": ["数制转换", "补码运算", "Cache原理", "指令流水线", "中断处理"],
        "操作系统": ["进程状态", "PV操作", "页面置换", "磁盘调度", "文件系统"],
        "计算机网络": ["OSI七层", "TCP三次握手", "IP路由", "HTTP协议", "DNS解析"],
        "数学一": ["极限计算", "矩阵秩", "条件概率", "微分方程", "重积分"],
        "英语一": ["词汇辨析", "长难句理解", "主旨推断", "细节定位", "翻译技巧"],
        "听力": ["短对话理解", "长对话细节", "短文主旨", "听写填空", "新闻听力"],
        "阅读": ["主旨大意", "细节定位", "推理判断", "词义猜测", "态度观点"],
        "写作": ["审题立意", "论证结构", "语言表达", "过渡衔接", "结尾升华"],
        "翻译": ["句子结构", "词汇准确", "语序调整", "长句拆分", "文化表达"],
        "政治": ["马原辩证法", "毛中特理论", "史纲时间线", "思修法基", "时政热点"],
    }
    for topic in topics:
        dims = difficulty_map.get(topic, [f"{topic}基础", f"{topic}进阶",
                f"{topic}应用", f"{topic}综合", f"{topic}拓展"])
        plan["topics"][topic] = {
            "questions": [
                {"id": i+1, "dimension": dims[i] if i < len(dims) else f"维度{i+1}",
                 "difficulty": "easy" if i < 2 else ("medium" if i < 4 else "hard")}
                for i in range(5)
            ],
            "scoring": "每题2分，满分10分"
        }
    return plan

def record_diagnostic(exam_name: str, scores: dict) -> dict:
    """记录摸底结果，计算初始掌握度并写入主数据
    scores: {"科目名": 得分(0-10), ...}
    """
    data = load_data(exam_name)
    if not data:
        return {"error": f"考试 '{exam_name}' 未找到"}
    results = {}
    for topic, score in scores.items():
        if topic not in data["topics"]:
            continue
        mastery = round(min(1.0, score / 10), 3)
        data["topics"][topic]["mastery"] = mastery
        data["topics"][topic]["quiz_scores"].append({
            "date": datetime.now().strftime("%Y-%m-%d"),
            "score": score, "total": 10, "type": "diagnostic"
        })
        results[topic] = {
            "score": score, "mastery": mastery,
            "level": ("精通" if mastery >= 0.8 else "熟练" if mastery >= 0.6
                      else "有基础" if mastery >= 0.4 else "入门" if mastery >= 0.2 else "零基础")
        }
    data["history"].append({
        "date": datetime.now().strftime("%Y-%m-%d"),
        "action": "diagnostic", "scores": scores
    })
    save_data(exam_name, data)
    avg = round(sum(r["mastery"] for r in results.values()) / len(results), 3) if results else 0
    weakest = sorted(results.items(), key=lambda x: x[1]["mastery"])[:3]
    strongest = sorted(results.items(), key=lambda x: -x[1]["mastery"])[:3]
    return {
        "exam": exam_name, "timestamp": datetime.now().isoformat(),
        "avg_mastery": avg, "results": results,
        "weakest": [(n, r["mastery"], r["level"]) for n, r in weakest],
        "strongest": [(n, r["mastery"], r["level"]) for n, r in strongest],
        "suggestion": _suggest_focus(results)
    }

def _suggest_focus(results: dict) -> str:
    avg = sum(r["mastery"] for r in results.values()) / len(results) if results else 0
    weak_count = sum(1 for r in results.values() if r["mastery"] < 0.3)
    if avg < 0.2:
        return "整体基础薄弱，建议先用2-3周打好基础再进入正式计划"
    elif weak_count >= len(results) // 2:
        return "多科基础薄弱，建议优先集中突破最弱的2-3科，其他科暂缓"
    elif avg >= 0.5:
        return "基础不错！可以直接进入强化阶段，重点突破薄弱项"
    else:
        return "基础参差不齐，建议薄弱科多分配时间，优势科适当精简"

def cli():
    if len(sys.argv) < 2:
        print("用法: diagnostic.py <command> [args]\n命令: plan, record")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "plan":
        r = generate_diagnostic(sys.argv[2])
        print(json.dumps(r, ensure_ascii=False, indent=2))
    elif cmd == "record":
        exam = sys.argv[2]
        scores = json.loads(sys.argv[3])
        r = record_diagnostic(exam, scores)
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"未知命令: {cmd}"); sys.exit(1)

if __name__ == "__main__":
    cli()
