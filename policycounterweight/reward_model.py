from dataclasses import dataclass
from types import MappingProxyType
from .cells import cells
from .keys import unique_keys
from .prior import smooth, validate_prior

@dataclass(frozen=True)
class RewardModel:
    table: MappingProxyType
    fallback: tuple[float, ...]
    training_keys: frozenset[str]

    def predict(self,group):
        return self.table.get(group,self.fallback)

    def validate(self,book):
        if book.actions != len(self.fallback):
            raise ValueError('reward model action space mismatch')
        if self.training_keys & unique_keys(book.rows):
            raise ValueError('reward model and evaluation log share keys')

def fit_reward(book, *, strength=1.0, center=0.5):
    validate_prior(strength,center)
    totals = cells(book.rows)
    groups = {row.group for row in book.rows}
    table = {group:tuple(smooth(*totals.get((group,action),(0,0)),strength,center)
                         for action in range(book.actions)) for group in groups}
    return RewardModel(MappingProxyType(table),(center,)*book.actions,unique_keys(book.rows))
