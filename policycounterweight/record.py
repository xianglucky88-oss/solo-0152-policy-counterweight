from dataclasses import dataclass
from math import isfinite
from .probability import distribution

@dataclass(frozen=True)
class Record:
    key: str
    group: str
    action: int
    reward: float
    logging: tuple[float, ...]

    def __post_init__(self):
        if any(not isinstance(v,str) or not v for v in (self.key,self.group)):
            raise ValueError('record key and context group required')
        logging = distribution(self.logging)
        if type(self.action) is not int or not 0 <= self.action < len(logging) or logging[self.action] <= 0:
            raise ValueError('sampled action must have positive logging probability')
        if not isfinite(self.reward) or not 0 <= self.reward <= 1:
            raise ValueError('reward must be in [0,1]')
        object.__setattr__(self,'logging',logging)
