from dataclasses import dataclass
from .confidence import Confidence

@dataclass(frozen=True)
class Contrast:
    baseline: float
    candidate: float
    difference: float
    interval: Confidence

    @property
    def lower_positive(self):
        return self.interval.lower > 0
