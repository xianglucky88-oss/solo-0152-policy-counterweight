"""Reward cells keyed by own selection and number of selected companions.

The problem's conditional-mean restriction states that, once a member's own
selection ``x`` and the number ``y`` of selected registered companions are
known, other members' identities or outcomes carry no further information about
the reward.  Rewards can therefore be pooled across teams into cells
``(x, y)``; each cell keeps the observed reward sum and count so its empirical
mean is the nonparametric estimate of the cell expectation.
"""
from collections import defaultdict
from dataclasses import dataclass
from math import fsum

from .team_mechanism import reachable_cells


def observed_cells(book):
    """Return ``{(x, y): (reward_sum, count)}`` from every observed member."""
    grouped = defaultdict(list)
    for team in book.teams:
        selected = {member.key for member in team.members if member.selected}
        for member in team.members:
            peers = team.companions[member.key]
            companions_selected = sum(peer in selected for peer in peers)
            grouped[(int(member.selected), int(companions_selected))].append(member.reward)
    return {cell: (fsum(values), len(values)) for cell, values in grouped.items()}


@dataclass(frozen=True)
class TeamGap:
    own_selected: int
    companions_selected: int
    kind: str
    detail: str

    @property
    def cell(self):
        return (self.own_selected, self.companions_selected)


class RewardTable:
    """Empirical reward means per cell with structural and empirical gaps."""

    def __init__(self, book):
        counts = observed_cells(book)
        means = {cell: total / n for cell, (total, n) in counts.items()}
        all_cells = set()
        reachable = set()
        for team in book.teams:
            for member in team.members:
                peers = len(team.companions[member.key])
                cells = {(x, y) for x in (0, 1) for y in range(peers + 1)}
                all_cells.update(cells)
                reachable.update(reachable_cells(team, member.key))
        missing = sorted(cell for cell in all_cells if cell not in means)
        gaps = tuple(
            TeamGap(
                x, y,
                'structural' if (x, y) not in reachable else 'missing_evidence',
                ('cell cannot occur under any recorded team mechanism'
                 if (x, y) not in reachable
                 else 'cell is reachable but never observed in the historical log'),
            )
            for (x, y) in missing
        )
        self._means = means
        self._counts = {cell: n for cell, (_, n) in counts.items()}
        self._gaps = gaps
        self._structural = frozenset(
            cell for cell in all_cells if cell not in reachable
        )

    @property
    def means(self):
        return dict(self._means)

    @property
    def counts(self):
        return dict(self._counts)

    @property
    def gaps(self):
        return self._gaps

    def reward(self, cell):
        return self._means[cell]

    def has(self, cell):
        return cell in self._means

    def is_structural(self, cell):
        return cell in self._structural
