from dataclasses import dataclass
from .rewards import RewardParts, predictions
from .weights import importance, restrict

@dataclass(frozen=True)
class Term:
    key: str
    group: str
    raw: float
    weight: float
    observed: float
    model: RewardParts

def terms(rows, targets, risk, model):
    items = []
    for row,target in zip(rows,targets):
        raw = importance(row,target)
        items.append(Term(row.key,row.group,raw,restrict(raw,risk.clip),row.reward,predictions(row,target,model)))
    return tuple(items)
