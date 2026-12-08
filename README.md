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

[项目规格](PROJECT_SPEC.md)
