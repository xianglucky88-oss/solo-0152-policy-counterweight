from dataclasses import dataclass
from .diagnostics import Diagnostics

@dataclass(frozen=True)
class Evaluation:
    method: str
    status: str
    value: float | None
    diagnostics: Diagnostics | None
    gaps: tuple = ()
