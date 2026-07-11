# AI考证复习规划师

> 基于Hermes Agent的智能备考助手——**先画像、再摸底、再选校、再分阶段规划**，用数据驱动个性化备考。

## 项目简介

### 选题来源
从AI实践场景清单中选择"AI考证复习规划师"，解决学生备考核心痛点：
- 网上经验贴不适合自己，计划赶不上变化
- 考研选校迷茫，不知道能考什么学校
- 会的反复学，不会的一直没练
- 170天的计划没有阶段感，中期容易放弃

### AI核心作用（没有AI根本做不到）
1. **摸底诊断** — 一次测试建立各科初始掌握度基线
2. **院校推荐** — 根据预估分数/地区/考试类型推荐冲刺-目标-保底三档
3. **分阶段规划** — 基础→强化→冲刺，每阶段有里程碑
4. **动态调整** — 每天测验后自动调整优先级，学得快的少花时间

## V3.0 功能全景

| 功能 | 模块 | 说明 |
|------|------|------|
| 👤 用户画像 | SKILL.md | 规划前全面收集基础/目标/约束 |
| 📝 摸底诊断 | diagnostic.py | 一次测试建立各科初始掌握度基线 |
| 🏫 院校推荐 | school_recommender.py | 46所院校，7区域，S/A/B/C/D五档推荐 |
| 📅 分阶段规划 | phase_planner.py | 基础→强化→冲刺三阶段+里程碑+周计划 |
| 📋 每日计划 | study_planner.py | 按掌握度×权重×紧迫度动态分配时间 |
| 🧪 智能测验 | study_planner.py | AI出题+EMA掌握度更新 |
| 📊 进度追踪 | study_planner.py | 薄弱识别+冲刺策略+连续性追踪 |

## 技术实现

- **AI引擎**: Hermes Agent
- **核心脚本**: Python标准库（4个脚本，共470行）
- **数据存储**: JSON文件
- **院校数据库**: 46所计算机类考研院校

## 仓库结构

```
ai-exam-planner/
├── skill/
│   ├── SKILL.md                         # 技能定义（V3.0，7阶段工作流）
│   ├── scripts/
│   │   ├── study_planner.py             # 复习规划核心（112行）
│   │   ├── school_recommender.py        # 院校推荐（95行）
│   │   ├── diagnostic.py               # 摸底诊断（128行）🆕
│   │   └── phase_planner.py             # 分阶段规划（135行）🆕
│   └── references/
│       ├── usage_guide.md               # 使用指南
│       └── school_database.json         # 院校数据库（46所）🆕扩充
├── data/                                # 测试数据
├── tests/test_record.md                 # 测试记录（10/10通过）
├── iteration/iteration_log.md           # 迭代说明（3轮迭代）
└── README.md
```

## 快速使用

```bash
# === 考研场景 ===
# 1. 初始化
python study_planner.py init "考研计算机" "数据结构,计组,OS,计网,数学一,英语一,政治" 170 4.0

# 2. 摸底诊断（建立初始掌握度）
python diagnostic.py plan "考研计算机"              # 生成试卷结构
python diagnostic.py record "考研计算机" '{"数据结构":7,"数学一":6,...}'  # 记录结果

# 3. 院校推荐
python school_recommender.py recommend '{"target_tier":"B","region":"华中","estimated_score":330}'

# 4. 分阶段规划
python phase_planner.py generate "考研计算机"       # 生成基础→强化→冲刺三阶段

# 5. 设置权重 + 每日计划
python study_planner.py weights "考研计算机" '{"数学一":2.0,"数据结构":1.5,...}'
python study_planner.py plan "考研计算机"

# 6. 每日测验
python study_planner.py quiz "考研计算机" "数据结构" 7 10
python study_planner.py status "考研计算机"
```

## 迭代历程

| 版本 | 核心改进 | 代码增量 | 解决痛点 |
|------|---------|---------|---------|
| V1.0 | 基础计划+测验+动态调整 | 112行 | — |
| V1.1 | 权重系统 | +20行 | 计划不符合考纲 |
| V2.0 | 院校推荐+用户画像 | +95行 | 选校迷茫 |
| **V3.0** | **摸底诊断+分阶段规划+院校扩充** | **+263行** | **全0起点、扁平计划** |

详见 [iteration/iteration_log.md](iteration/iteration_log.md)

## 测试结果

**10/10全通过**，详见 [tests/test_record.md](tests/test_record.md)

## 适合群体

- 考研学生（选校+备考全流程）
- 考公/考四六级/考证的学生
- 任何有明确考试目标和时间压力的学习者

## 许可证

MIT License
