from types import MappingProxyType
from .probability import distribution

class Policy:
    def __init__(self, groups, *, fallback=None):
        self._values = MappingProxyType({key: distribution(values) for key,values in groups.items()})
        self._fallback = None if fallback is None else distribution(fallback)

    def probabilities(self, group, actions):
        result = self._values.get(group,self._fallback)
        if result is None or len(result) != actions:
            raise ValueError(f'undefined policy or incompatible action space for {group!r}')
        return result
