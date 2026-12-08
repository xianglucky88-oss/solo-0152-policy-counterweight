from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Risk:
    min_ess: float = 1.0
    clip: float | None = None

    def __post_init__(self):
        if not isfinite(self.min_ess) or self.min_ess <= 0:
            raise ValueError('invalid minimum effective sample size')
        if self.clip is not None and (not isfinite(self.clip) or self.clip <= 0):
            raise ValueError('invalid clipping threshold')
