---
name: ai-exam-planner
description: "Use when user needs to plan certification exam study, track mastery, or adjust study schedules. AI-powered exam study planner with diagnostic baseline, phased planning, and school recommendation for postgraduate exams."
version: 3.0.0
author: AI Exam Planner
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [study, exam, planner, education, certification, postgraduate]
    related_skills: [knowledge-management]
---

# AI考证复习规划师

## Overview

AI考证复习规划师是基于Hermes Agent的智能备考助手。**先画像、再摸底、再选校、再分阶段规划**，用数据驱动个性化备考方案。

**AI核心价值**：没有AI根本做不到——传统做法是找固定计划表，但每个人基础不同、目标不同、学习速度不同。本Skill让AI充当私人教练，通过摸底测试建立基线、分阶段动态调整、按掌握度分配时间。

## When to Use

- 用户要备考（四六级/考研/考公/专业证书），需要制定复习计划
- 考研用户需要选校分析和推荐
- 用户想了解自己各科基础水平，找薄弱环节
- 用户已有计划但想根据进度动态调整

**Don't use for:** 无明确考试目标的知识学习、在线课程跟进

## Workflow

### Phase 0: 用户画像（必做）

**不出画像不给计划。** 通过对话自然收集：

| 维度 | 必问 | 选问 |
|------|------|------|
| 考试信息 | 考什么、目标院校/等级 | 专业方向、学硕/专硕 |
| 时间 | 考试日期、每天可用时间 | 周末是否有更多时间 |
| 基础 | 相关科目当前水平 | 高考/大学成绩参考 |
| 约束 | 偏好地区、在职/在校 | 经济条件、是否有研友 |

**考研额外项**：本科专业、数学基础、目标院校层次、偏好地区、是否接受调剂

### Phase 1: 摸底诊断（强烈推荐）

**初始化考试后、生成计划前，先做一次摸底测试。** 避免"全0"的无效起点。

```bash
# 初始化考试
python skill/scripts/study_planner.py init "<考试名>" "<科目1>,<科目2>,..." <天数> <小时>

# 生成摸底试卷结构（AI据此出题）
python skill/scripts/diagnostic.py plan "<考试名>"
```

AI根据返回的题目结构，为每个科目出5道题（覆盖easy/medium/hard），用户作答后记录：

```bash
# 记录摸底结果，自动计算初始掌握度
python skill/scripts/diagnostic.py record "<考试名>" '{"科目1": 分数, "科目2": 分数, ...}'
```

返回值包含：各科掌握度+水平标签、最弱/最强3科、AI学习建议。

**AI出题规则**：
- 每科5题，覆盖基础/应用/综合三个难度
- 考研场景：优先出真题风格题目
- 四级场景：模拟真实题型
- 政治等后期科目可以全0（正常）

### Phase 2: 院校推荐（考研专属）

```bash
python skill/scripts/school_recommender.py recommend '{"target_tier":"B","region":"华中","estimated_score":330}'
```

**AI负责**：根据摸底结果预估考研总分，推荐冲刺-目标-保底三档院校，分析报录比和就业。

### Phase 3: 分阶段规划

**将备考周期拆分为基础→强化→冲刺三阶段**，而非一张扁平的时间表：

```bash
python skill/scripts/phase_planner.py generate "<考试名>"
```

返回：各阶段时间区间、学习目标、里程碑、时间分配、第1周详细计划。

| 阶段 | 占比 | 核心策略 |
|------|------|---------|
| 基础期 | 45% | 理解为主，教材过一遍，建立知识框架 |
| 强化期 | 35% | 刷题为主，做题→错题→回顾，形成闭环 |
| 冲刺期 | 20% | 模考+查漏，错题本反复看，政治突击 |

### Phase 4: 设置权重 + 生成每日计划

```bash
python skill/scripts/study_planner.py weights "<考试名>" '{"科目": 权重}'
python skill/scripts/study_planner.py plan "<考试名>"
```

AI根据当前阶段和摸底结果，给出具体学习内容和方法建议。

### Phase 5: 每日测验 + 动态调整

```bash
python skill/scripts/study_planner.py quiz "<考试名>" "<科目>" <得分> <总分>
```

掌握度通过EMA更新(α=0.3)，计划自动调整。

### Phase 6: 状态查看 + 阶段检查

```bash
python skill/scripts/study_planner.py status "<考试名>"
```

每个阶段结束时，AI主动检查里程碑达成情况，调整下一阶段策略。

## Key Design Principles

1. **先画像再摸底再规划** — 不了解用户、不知道基础就出计划是无效的
2. **摸底建立基线** — 一次诊断测试比100次猜测更准确
3. **分阶段有节奏** — 基础→强化→冲刺，每个阶段有明确目标和里程碑
4. **AI负责决策，脚本负责数据** — 算法在脚本，智能在AI
5. **EMA掌握度** — 避免单次成绩过度影响，α=0.3

## Common Pitfalls

1. **跳过摸底** — 全0起步的计划等于均分，浪费前期时间
2. **院校数据库过时** — 分数线每年变化，提醒用户核实
3. **政治太早开始** — 考研政治9月开始完全来得及
4. **忽略阶段检查** — 每阶段结束必须回顾里程碑，及时调整
5. **每天只学不测** — 没有数据反馈计划无法动态调整

## Verification Checklist

- [ ] Phase 0完成：已收集考试类型、基础、时间、地区偏好
- [ ] Phase 1完成：摸底测试已做，初始掌握度非全0
- [ ] Phase 2完成（考研）：院校推荐已生成，目标已确认
- [ ] Phase 3完成：三阶段规划已生成，用户了解里程碑
- [ ] Phase 4完成：权重已设，每日计划已出
- [ ] Phase 5验证：quiz后掌握度正确更新，计划动态调整
- [ ] 阶段转换时：里程碑检查 + 策略调整
