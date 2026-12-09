"""Team-level evaluation, contribution decomposition and paired intervals."""
from collections import defaultdict
from dataclasses import dataclass
from math import fsum
from .confidence import Confidence
from .quantile import quantile
from .resample import draws
from .team_arrangements import ARRANGEMENTS, build_arrangements
from .team_cells import RewardTable, TeamGap
from .team_decompose import cell_coefficients, required_cells

BASELINE = 'baseline'
OWN_CHANGED = 'own_changed'
PEERS_CHANGED = 'peers_changed'
CANDIDATE = 'candidate'

ESTIMAND_ORDER = (
    BASELINE,
    OWN_CHANGED,
    PEERS_CHANGED,
    CANDIDATE,
    'own_effect',
    'peer_effect',
    'interaction',
    'total_difference',
)

# How the interaction is shared between the member and the companion side.
SPLIT_FACTOR = 0.5


@dataclass(frozen=True)
class EstimandResult:
    name: str
    value: float | None
    interval: Confidence | None
    blocked_by: tuple[TeamGap, ...]


@dataclass(frozen=True)
class TeamEvaluation:
    baseline: float | None
    candidate: float | None
    arrangements: dict
    contributions: dict
    total_difference: EstimandResult
    own_contribution: EstimandResult
    peer_contribution: EstimandResult
    interaction: EstimandResult
    gaps: tuple[TeamGap, ...]
    member_count: int
    team_count: int
    seed: int
    repetitions: int
    level: float

    @property
    def identifiable(self):
        return self.total_difference.value is not None

    @property
    def decomposition_complete(self):
        return all(result.value is not None for result in (
            self.own_contribution,
            self.peer_contribution,
            self.interaction,
        ))


def _arrangement_maps(book, policy):
    return {team.key: build_arrangements(team, policy) for team in book.teams}


def _cells_needed(book, arrangement_maps, estimand):
    needed = set()
    for team in book.teams:
        for member in team.members:
            probabilities = arrangement_maps[team.key][member.key]
            needed.update(required_cells(probabilities, estimand))
    return frozenset(needed)


def _blocking_gaps(table, cells_needed):
    return tuple(gap for gap in table.gaps if gap.cell in cells_needed)


def _member_value(probabilities, cell_means, estimand):
    """Estimand contribution for one member; ``None`` if a cell is unavailable."""
    total = 0.0
    for cell, coefficient in cell_coefficients(probabilities, estimand).items():
        if abs(coefficient) <= 1e-15:
            continue
        if cell not in cell_means:
            return None
        total += coefficient * cell_means[cell]
    return total


def _population_value(book, arrangement_maps, cell_means, estimand):
    values = []
    for team in book.teams:
        for member in team.members:
            value = _member_value(arrangement_maps[team.key][member.key],
                                  cell_means, estimand)
            if value is None:
                return None
            values.append(value)
    return fsum(values) / len(values)


def _resampled_cell_means(book, pick):
    """Pool reward cells over the resampled teams (members stay inside teams)."""
    rows = []
    for team_index in pick:
        team = book.teams[team_index]
        selected = {member.key for member in team.members if member.selected}
        for member in team.members:
            peers = team.companions[member.key]
            count = sum(peer in selected for peer in peers)
            rows.append(((int(member.selected), count), member.reward))
    totals = defaultdict(float)
    counts = defaultdict(int)
    for cell, reward in rows:
        totals[cell] += reward
        counts[cell] += 1
    return {cell: totals[cell] / counts[cell] for cell in totals}


def _interval(book, arrangement_maps, needed_cells, estimand, seed, repetitions, level):
    samples = []
    rejected = 0
    for pick in draws(len(book.teams), seed, repetitions):
        cell_means = _resampled_cell_means(book, pick)
        # A resample without a required cell cannot evaluate the estimand.
        if any(cell not in cell_means for cell in needed_cells):
            rejected += 1
            continue
        value = _population_value(book, arrangement_maps, cell_means, estimand)
        if value is None:
            rejected += 1
        else:
            samples.append(value)
    if len(samples) < 2:
        return None
    ordered = sorted(samples)
    tail = (1 - level) / 2
    return Confidence(quantile(ordered, tail), quantile(ordered, 1 - tail),
                      len(samples), rejected)


def evaluate_teams(book, policy, *, seed=0, repetitions=100, level=0.95):
    """Evaluate the original and independent-opportunity schemes on teams."""
    if not 0 < level < 1:
        raise ValueError('invalid confidence level')
    if type(repetitions) is not int or repetitions < 2 or type(seed) is not int:
        raise ValueError('invalid bootstrap settings')
    table = RewardTable(book)
    arrangement_maps = _arrangement_maps(book, policy)
    cell_means = table.means

    results = {}
    for estimand in ESTIMAND_ORDER:
        needed = _cells_needed(book, arrangement_maps, estimand)
        blocked = _blocking_gaps(table, needed)
        point = _population_value(book, arrangement_maps, cell_means, estimand)
        interval = None
        if point is not None:
            interval = _interval(book, arrangement_maps, needed, estimand,
                                 seed, repetitions, level)
        results[estimand] = EstimandResult(estimand, point, interval, blocked)

    # Each side keeps its own single-change effect; the joint-only interaction
    # is split equally between the member and the companion side.
    own = results['own_effect']
    peer = results['peer_effect']
    interaction = results['interaction']
    total = results['total_difference']

    def split(result, factor):
        if result.value is None or result.interval is None:
            return EstimandResult(result.name, result.value, None, result.blocked_by)
        interval = result.interval
        scaled = Confidence(factor * interval.lower, factor * interval.upper,
                            interval.accepted, interval.rejected)
        return EstimandResult(result.name, factor * result.value, scaled,
                              result.blocked_by)

    own_side = _combine(own, split(interaction, SPLIT_FACTOR), 'own_credited')
    peer_side = _combine(peer, split(interaction, SPLIT_FACTOR), 'peer_credited')

    arrangements = {name: results[name] for name in ARRANGEMENTS}
    contributions = {
        'own_credited': own_side,
        'peer_credited': peer_side,
        'own_effect': own,
        'peer_effect': peer,
        'interaction': interaction,
    }
    return TeamEvaluation(
        baseline=results[BASELINE].value,
        candidate=results[CANDIDATE].value,
        arrangements=arrangements,
        contributions=contributions,
        total_difference=total,
        own_contribution=own_side,
        peer_contribution=peer_side,
        interaction=interaction,
        gaps=table.gaps,
        member_count=book.member_count,
        team_count=len(book.teams),
        seed=seed,
        repetitions=repetitions,
        level=level,
    )


def _combine(first, second, name):
    blocked = tuple({gap.cell: gap for gap in first.blocked_by + second.blocked_by}.values())
    if first.value is None or second.value is None or first.interval is None \
            or second.interval is None:
        return EstimandResult(name, None, None, blocked)
    left, right = first.interval, second.interval
    # Both sides use the same team-level resamples, so the combined interval
    # keeps the same accepted/rejected counts rather than adding them twice.
    interval = Confidence(left.lower + right.lower, left.upper + right.upper,
                          left.accepted, left.rejected)
    return EstimandResult(name, first.value + second.value, interval, blocked)
