# Policy Counterweight

读取分配动作、概率和回报以及候选策略，检查行动支持集，在风险阈值下计算 IPS、SNIPS、DR 和区段证据，用配对比较评估切换。

面向只有已选行动实际回报的离线模型评估。输入为独立记录的有限动作日志，含每条完整分配概率和上下文组。目标策略按组给出动作分布。对每条日志检查支持缺口，对总体计算原始和使用的有效样本量。

## Python API

```python
from policycounterweight import Logbook, Policy, Record, evaluate

log = Logbook((Record("a", "north", 0, 0.8, (0.5, 0.5)),
               Record("b", "north", 1, 0.2, (0.5, 0.5))))
print(evaluate(log, Policy({}, fallback=(0.75, 0.25)), method="snips"))
```

## Linux 运行方式

需要 Python 3.11.2，依赖均来自标准库。从仓库根目录运行以下命令，编译源码并运行全部示例。

```sh
python3 -m compileall -q policycounterweight examples
python3 -B -m examples
```

也可使用 Docker。构建阶段核对 Python 版本并编译包，默认命令运行全部示例。

```sh
docker build -t policycounterweight .
docker run --rm --network none policycounterweight
```

| 场景 | 独立运行 | 预期结果 |
| --- | --- | --- |
| 重要性估计 | `python3 -B -m examples ips` | 结果与手算相符 |
| 比值归一 | `python3 -B -m examples snips` | 当分母偏离样本数时两者分离 |
| 奖励修正 | `python3 -B -m examples dr` | 模型偏差由观测残差校正 |
| 可识别性 | `python3 -B -m examples support` | 缺口指向目标质量和原记录 |
| 有效样本量 | `python3 -B -m examples overlap` | 低重叠明确停用估计 |
| 权重裁剪 | `python3 -B -m examples clipping` | 同时观察裁剪量及收益变化 |
| 分区报告 | `python3 -B -m examples slice` | 保留每个分区的估计和状态 |
| 区间重采样 | `python3 -B -m examples bootstrap` | 输出可重复区间和拒绝数量 |
| 配对比较 | `python3 -B -m examples paired` | 同策略区间退化为零 |
| 奖励预测训练边界 | `python3 -B -m examples reward_fit` | 未见分组使用先验 |
| 团队回报分解 | `python3 -B -m examples team_decomposition` | 本人与同伴贡献分账，交互项平分 |
| 团队支持缺口 | `python3 -B -m examples team_support_gap` | 缺失必要单元时停用受影响结果，保留可估部分 |

[项目规格](PROJECT_SPEC.md)

## 团队分流评估

团队日志记录成员、登记同伴、实际入选结果和 `[0,1]` 回报。历史分流可以是成员独立抽取，也可以是队内等概率抽取固定人数；待比较的 `TeamPolicy` 始终为每名成员登记独立入选机会。

```python
from policycounterweight import (
    FIXED_COUNT, INDEPENDENT, Team, TeamAssignment, TeamLogbook,
    TeamMember, TeamPolicy, evaluate_teams,
)

book = TeamLogbook((
    Team('t1',
         (TeamMember('a', selected=True, reward=0.6, marginal=0.5),
          TeamMember('b', selected=False, reward=0.3, marginal=0.5)),
         {'a': ('b',), 'b': ('a',)},
         TeamAssignment(INDEPENDENT)),
    Team('t2',
         (TeamMember('c', selected=True, reward=0.7, marginal=1 / 2),
          TeamMember('d', selected=False, reward=0.4, marginal=1 / 2)),
         {'c': ('d',), 'd': ('c',)},
         TeamAssignment(FIXED_COUNT, count=1)),
))
report = evaluate_teams(book, TeamPolicy(fallback=0.7), seed=3, repetitions=100)
```

报告包含原方案和新方案的成员平均回报、只改本人机会与只改同伴机会的安排回报、总差及可复现的团队配对区间。本人单独改变的部分归本人，同伴单独改变的部分归同伴，只有共同改变才产生的交互项由双方平分。历史缺少某单元时，受影响结果标记为不可估并列出缺口，仍可估的总差和区间继续给出。
