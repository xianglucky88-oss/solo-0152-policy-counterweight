from dataclasses import dataclass
from .quantile import quantile

@dataclass(frozen=True)
class Confidence:
    lower: float
    upper: float
    accepted: int
    rejected: int

def bounds(samples, rejected, level):
    if not 0 < level < 1 or len(samples) < 2:
        raise ValueError('insufficient valid resamples or invalid confidence level')
    ordered = sorted(samples)
    tail = (1-level)/2
    return Confidence(quantile(ordered,tail),quantile(ordered,1-tail),len(samples),rejected)
