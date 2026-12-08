from dataclasses import dataclass
from .support import gaps
from .terms import terms

@dataclass(frozen=True)
class Prepared:
    terms: tuple
    gaps: tuple

def prepare(book, policy, risk, model):
    if model is not None:
        model.validate(book)
    target = tuple(policy.probabilities(row.group,book.actions) for row in book.rows)
    holes = tuple(item for row,probs in zip(book.rows,target) for item in gaps(row,probs))
    return Prepared(() if holes else terms(book.rows,target,risk,model),holes)
