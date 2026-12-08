from dataclasses import dataclass
from .overlap import effective_sample_size

@dataclass(frozen=True)
class Diagnostics:
    count: int
    raw_ess: float
    used_ess: float
    clipped: int
    maximum: float

def summarize(terms):
    raw = tuple(term.raw for term in terms)
    used = tuple(term.weight for term in terms)
    return Diagnostics(len(terms),effective_sample_size(raw),effective_sample_size(used),
                       sum(a>b for a,b in zip(raw,used)),max(raw,default=0))
