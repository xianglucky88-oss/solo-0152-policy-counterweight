"""Records for team-based assignment with registered companions.

A :class:`TeamMember` captures one member's own selection outcome, the reward
observed for that outcome and the marginal probability with which the member was
selected by the historical team assignment.  A :class:`Team` additionally knows
which peers each member registered and which assignment mechanism produced the
historical outcomes.
"""
from dataclasses import dataclass
from math import isfinite

INDEPENDENT = 'independent'
FIXED_COUNT = 'fixed_count'


@dataclass(frozen=True)
class TeamMember:
    key: str
    selected: bool
    reward: float
    marginal: float

    def __post_init__(self):
        if not isinstance(self.key, str) or not self.key:
            raise ValueError('member key required')
        if not isinstance(self.selected, bool):
            raise ValueError('selection outcome must be a boolean')
        if not isfinite(self.reward) or not 0 <= self.reward <= 1:
            raise ValueError('reward must follow the [0,1] evaluation convention')
        marginal = float(self.marginal)
        if not isfinite(marginal) or not 0 <= marginal <= 1:
            raise ValueError('marginal selection probability must be in [0,1]')
        if self.selected and marginal <= 0:
            raise ValueError('selected member must have positive selection probability')
        object.__setattr__(self, 'marginal', marginal)


@dataclass(frozen=True)
class TeamAssignment:
    """Historical assignment mechanism used by one team.

    ``mode`` is :data:`INDEPENDENT` for per-member independent draws (the
    stored member marginals then describe each draw) or :data:`FIXED_COUNT`
    for drawing exactly ``count`` distinct members uniformly from the team.
    """

    mode: str
    count: int | None = None

    def __post_init__(self):
        if self.mode not in (INDEPENDENT, FIXED_COUNT):
            raise ValueError('assignment mode must be independent or fixed_count')
        if self.mode == FIXED_COUNT:
            if type(self.count) is not int or self.count <= 0:
                raise ValueError('fixed-count assignment requires a positive count')
        elif self.count is not None:
            raise ValueError('independent assignment must not carry a fixed count')

    @property
    def independent(self):
        return self.mode == INDEPENDENT


@dataclass(frozen=True)
class Team:
    key: str
    members: tuple[TeamMember, ...]
    companions: dict[str, tuple[str, ...]] | None = None
    assignment: TeamAssignment | None = None

    def __post_init__(self):
        if not isinstance(self.key, str) or not self.key:
            raise ValueError('team key required')
        members = tuple(self.members)
        if not members:
            raise ValueError('team requires at least one member')
        keys = tuple(member.key for member in members)
        if len(set(keys)) != len(keys):
            raise ValueError('member keys must be unique within a team')
        index = {key: i for i, key in enumerate(keys)}
        registry = self.companions
        if registry is None:
            registry = {key: () for key in keys}
        normalized = {}
        for key in keys:
            peers = tuple(registry.get(key, ()))
            if any(not isinstance(peer, str) for peer in peers) or len(set(peers)) != len(peers):
                raise ValueError('registered companions must be distinct member keys')
            unknown = [peer for peer in peers if peer not in index]
            if unknown:
                raise ValueError(f'companion {unknown[0]!r} is not a team member of {self.key!r}')
            if key in peers:
                raise ValueError('a member cannot register itself as a companion')
            normalized[key] = peers
        object.__setattr__(self, 'members', members)
        object.__setattr__(self, 'companions', _FrozenRegistry(normalized))
        assignment = self.assignment
        if assignment is None:
            assignment = TeamAssignment(INDEPENDENT)
        if not isinstance(assignment, TeamAssignment):
            raise ValueError('assignment must be a TeamAssignment')
        size = len(members)
        if not assignment.independent and assignment.count >= size:
            raise ValueError('fixed count must be smaller than the team size')
        if not assignment.independent:
            chosen = sum(member.selected for member in members)
            if chosen != assignment.count:
                raise ValueError('observed selections must match the fixed assignment count')
            expected = assignment.count / size
            if any(abs(member.marginal - expected) > 1e-12 for member in members):
                raise ValueError('fixed-count marginals must equal count / team size')
        object.__setattr__(self, 'assignment', assignment)

    @property
    def size(self):
        return len(self.members)

    def member(self, key):
        for member in self.members:
            if member.key == key:
                return member
        raise KeyError(key)


class _FrozenRegistry:
    """Read-only member-key to companion-key tuple mapping."""

    def __init__(self, values):
        self._values = dict(values)

    def get(self, key, default=None):
        return self._values.get(key, default)

    def __getitem__(self, key):
        return self._values[key]

    def keys(self):
        return self._values.keys()

    def items(self):
        return self._values.items()

    def __eq__(self, other):
        return isinstance(other, _FrozenRegistry) and self._values == other._values

    def __repr__(self):
        return f'_FrozenRegistry({self._values!r})'
