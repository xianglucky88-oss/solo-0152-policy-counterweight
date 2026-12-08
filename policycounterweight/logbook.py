from dataclasses import dataclass
from .keys import unique_keys

@dataclass(frozen=True)
class Logbook:
    rows: tuple

    def __post_init__(self):
        rows = tuple(self.rows)
        if not rows or any(len(row.logging) != len(rows[0].logging) for row in rows):
            raise ValueError('log requires common nonempty action space')
        unique_keys(rows)
        object.__setattr__(self,'rows',rows)

    @property
    def actions(self):
        return len(self.rows[0].logging)
