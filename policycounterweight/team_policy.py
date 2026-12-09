"""Counterfactual policy that registers each member's independent opportunity.

Unlike the historical team mechanisms (which may draw a fixed number of members
jointly), a :class:`TeamPolicy` always selects members independently with
explicit Bernoulli probabilities.
"""
from math import isfinite


class TeamPolicy:
    def __init__(self, probabilities=None, *, fallback=None):
        values = {} if probabilities is None else dict(probabilities)
        for key, value in values.items():
            self._check(key, value)
            values[key] = float(value)
        self._values = values
        if fallback is None:
            self._fallback = None
        else:
            self._check('fallback', fallback)
            self._fallback = float(fallback)

    @staticmethod
    def _check(key, value):
        if not isinstance(key, str) or not key:
            raise ValueError('member key required')
        if not isfinite(float(value)) or not 0 <= float(value) <= 1:
            raise ValueError(f'selection probability for {key!r} must be in [0,1]')

    def probability(self, key):
        value = self._values.get(key, self._fallback)
        if value is None:
            raise ValueError(f'no independent selection probability registered for {key!r}')
        return value
