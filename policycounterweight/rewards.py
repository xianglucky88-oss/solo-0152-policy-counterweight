from dataclasses import dataclass
from math import fsum

@dataclass(frozen=True)
class RewardParts:
    direct: float
    residual: float

def predictions(row, target, model):
    if model is None:
        return RewardParts(0.0,row.reward)
    table = model.predict(row.group)
    return RewardParts(fsum(p*q for p,q in zip(target,table)),row.reward-table[row.action])
