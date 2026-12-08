from dataclasses import dataclass

@dataclass(frozen=True)
class SupportGap:
    key: str
    action: int
    target_mass: float

def gaps(row, target):
    return tuple(SupportGap(row.key,i,q) for i,(p,q) in enumerate(zip(row.logging,target)) if p == 0 and q > 0)
