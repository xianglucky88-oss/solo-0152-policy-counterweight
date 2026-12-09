"""Hand-checked team evaluation scenarios."""
from math import isclose

from policycounterweight import (
    FIXED_COUNT,
    INDEPENDENT,
    Team,
    TeamAssignment,
    TeamLogbook,
    TeamMember,
    TeamPolicy,
    evaluate_teams,
)


def _independent_two_member_book():
    # Two-member teams, each member registers the other one, independent
    # historical draws with marginal 0.5.  The four teams realize all four
    # cells (x = own selection, y = companion selection).
    def team(team_key, first, second, first_reward, second_reward):
        members = (
            TeamMember(first, selected=first_reward[0], reward=first_reward[1], marginal=0.5),
            TeamMember(second, selected=second_reward[0], reward=second_reward[1], marginal=0.5),
        )
        return Team(team_key, members,
                    {first: (second,), second: (first,)},
                    TeamAssignment(INDEPENDENT))

    teams = (
        team('t00a', 'a00', 'b00', (False, 0.31), (False, 0.29)),
        team('t00b', 'c00', 'd00', (False, 0.27), (False, 0.33)),
        team('t01a', 'a01', 'b01', (False, 0.20), (True, 0.42)),
        team('t01b', 'c01', 'd01', (False, 0.24), (True, 0.38)),
        team('t10a', 'a10', 'b10', (True, 0.40), (False, 0.18)),
        team('t10b', 'c10', 'd10', (True, 0.44), (False, 0.16)),
        team('t11a', 'a11', 'b11', (True, 0.10), (True, 0.12)),
        team('t11b', 'c11', 'd11', (True, 0.14), (True, 0.08)),
    )
    return TeamLogbook(teams)


def test_independent_full_support():
    book = _independent_two_member_book()
    policy = TeamPolicy(fallback=0.8)
    report = evaluate_teams(book, policy, seed=7, repetitions=50)

    # Cell means pooled from the eight teams (four observations per cell):
    r00 = (0.31 + 0.29 + 0.27 + 0.33) / 4
    r01 = (0.20 + 0.18 + 0.24 + 0.16) / 4
    r10 = (0.40 + 0.42 + 0.44 + 0.38) / 4
    r11 = (0.10 + 0.12 + 0.14 + 0.08) / 4

    # Baseline marginals 0.5 for everyone: each cell has probability 0.25.
    expected_baseline = (r00 + r01 + r10 + r11) / 4
    assert isclose(report.baseline, expected_baseline)

    # Candidate: own 0.8, companions 0.8, independent.
    def expected(own_p, peer_p):
        return (
            (1 - own_p) * (1 - peer_p) * r00
            + (1 - own_p) * peer_p * r01
            + own_p * (1 - peer_p) * r10
            + own_p * peer_p * r11
        )

    assert isclose(report.candidate, expected(0.8, 0.8))
    own_only = expected(0.8, 0.5)
    peer_only = expected(0.5, 0.8)
    assert isclose(report.arrangements['own_changed'].value, own_only)
    assert isclose(report.arrangements['peers_changed'].value, peer_only)

    own_effect = own_only - expected_baseline
    peer_effect = peer_only - expected_baseline
    interaction = expected(0.8, 0.8) - own_only - peer_only + expected_baseline
    assert isclose(report.contributions['own_effect'].value, own_effect)
    assert isclose(report.contributions['peer_effect'].value, peer_effect)
    assert isclose(report.interaction.value, interaction)
    assert isclose(report.own_contribution.value, own_effect + 0.5 * interaction)
    assert isclose(report.peer_contribution.value, peer_effect + 0.5 * interaction)
    assert isclose(
        report.own_contribution.value + report.peer_contribution.value,
        report.total_difference.value,
    )
    interval = report.total_difference.interval
    # Each cell is covered by two of the eight teams, but a bootstrap draw can
    # still omit all teams of one cell; accepted/rejected are exposed publicly.
    assert interval.accepted + interval.rejected == 50 and interval.accepted >= 2
    assert interval.lower <= report.total_difference.value <= interval.upper

    # Reproducibility with the same seed.
    again = evaluate_teams(book, policy, seed=7, repetitions=50)
    assert again.total_difference.interval == interval
    assert not report.gaps
    print('independent full support OK',
          report.baseline, report.candidate, report.total_difference.value,
          'resamples accepted/rejected =', interval.accepted, interval.rejected)


def test_sparse_history_exposes_rejected_resamples():
    # Four teams, each carrying a distinct cell: many resamples miss a cell.
    def team(team_key, first, second, first_state, second_state):
        return Team(
            team_key,
            (TeamMember(first, selected=first_state[0], reward=first_state[1], marginal=0.5),
             TeamMember(second, selected=second_state[0], reward=second_state[1], marginal=0.5)),
            {first: (second,), second: (first,)},
            TeamAssignment(INDEPENDENT),
        )

    book = TeamLogbook((
        team('s00', 's1', 's2', (False, 0.3), (False, 0.3)),
        team('s01', 's3', 's4', (False, 0.2), (True, 0.4)),
        team('s10', 's5', 's6', (True, 0.4), (False, 0.2)),
        team('s11', 's7', 's8', (True, 0.1), (True, 0.1)),
    ))
    report = evaluate_teams(book, TeamPolicy(fallback=0.8), seed=7, repetitions=50)
    interval = report.total_difference.interval
    assert interval.rejected > 0 and interval.accepted >= 2
    # Same seed reproduces the exact rejection pattern.
    assert evaluate_teams(book, TeamPolicy(fallback=0.8), seed=7,
                          repetitions=50).total_difference.interval == interval
    print('sparse bootstrap rejection OK', interval)


def test_fixed_count_gap_reporting():
    # Three members, fixed count 1: exactly one selected, so each member only
    # ever sees cells (1, 0) when chosen, or (0, 1) when not (one companion
    # chosen among the two registered peers).
    members = (
        TeamMember('f1', selected=True, reward=0.70, marginal=1 / 3),
        TeamMember('f2', selected=False, reward=0.50, marginal=1 / 3),
        TeamMember('f3', selected=False, reward=0.60, marginal=1 / 3),
    )
    companions = {
        'f1': ('f2', 'f3'),
        'f2': ('f1', 'f3'),
        'f3': ('f1', 'f2'),
    }
    book = TeamLogbook((Team('fixed', members, companions,
                             TeamAssignment(FIXED_COUNT, count=1)),))
    policy = TeamPolicy(fallback=0.4)
    report = evaluate_teams(book, policy, seed=11, repetitions=40)

    gap_cells = {gap.cell for gap in report.gaps}
    # With one selection in a three-member team the cells (0,0), (0,2),
    # (1,1), (1,2) cannot occur for any member; only (1,0)/(0,1) are observed.
    assert gap_cells == {(0, 0), (0, 2), (1, 1), (1, 2)}
    assert all(gap.kind == 'structural' for gap in report.gaps)

    # The independent candidate scheme places mass on structural cells, so the
    # total difference cannot be estimated from this history.
    assert report.total_difference.value is None
    assert report.total_difference.interval is None
    blocked = {gap.cell for gap in report.total_difference.blocked_by}
    assert blocked == gap_cells
    # The baseline arrangement itself is estimable from the observed cells.
    assert report.arrangements['baseline'].value is not None
    print('fixed-count gaps OK', sorted(gap_cells),
          'blocked total diff:', sorted(blocked))


def test_partial_identifiability_keeps_estimable_total():
    # With no registered companions the reachable (and observed) cells are just
    # (0,0) and (1,0).  Every arrangement, including the independent candidate,
    # only needs those two cells, so the total difference stays estimable even
    # though this is a fixed-count history; peer effect and interaction vanish.
    members = (
        TeamMember('h1', selected=True, reward=0.70, marginal=1 / 3),
        TeamMember('h2', selected=False, reward=0.50, marginal=1 / 3),
        TeamMember('h3', selected=False, reward=0.60, marginal=1 / 3),
    )
    book = TeamLogbook((
        Team('solo', members,
             {key: () for key in ('h1', 'h2', 'h3')},
             TeamAssignment(FIXED_COUNT, count=1)),
    ))
    report = evaluate_teams(book, TeamPolicy(fallback=0.4), seed=5, repetitions=40)
    assert report.identifiable
    assert report.total_difference.interval is not None
    assert isclose(
        report.own_contribution.value + report.peer_contribution.value,
        report.total_difference.value,
    )
    assert report.interaction.value == 0
    assert report.contributions['peer_effect'].value == 0
    print('partial identifiability OK',
          report.baseline, report.candidate, report.total_difference.value)


def test_mixed_history_classifies_gaps_by_reachability():
    # A fixed-count team cannot realize (0,0)/(1,1), but an independent team
    # in the same logbook does: those cells are observed and must not appear
    # as gaps at all.
    def indep_team(team_key, first, second, first_state, second_state):
        return Team(
            team_key,
            (TeamMember(first, selected=first_state[0], reward=first_state[1], marginal=0.5),
             TeamMember(second, selected=second_state[0], reward=second_state[1], marginal=0.5)),
            {first: (second,), second: (first,)},
            TeamAssignment(INDEPENDENT),
        )

    teams = (
        indep_team('i00', 'i1', 'i2', (False, 0.31), (False, 0.29)),
        indep_team('i01', 'i3', 'i4', (False, 0.20), (True, 0.42)),
        indep_team('i10', 'i5', 'i6', (True, 0.40), (False, 0.18)),
        indep_team('i11', 'i7', 'i8', (True, 0.10), (True, 0.12)),
        Team('fix',
             (TeamMember('g1', True, 0.60, 0.5), TeamMember('g2', False, 0.30, 0.5)),
             {'g1': ('g2',), 'g2': ('g1',)},
             TeamAssignment(FIXED_COUNT, count=1)),
    )
    book = TeamLogbook(teams)
    report = evaluate_teams(book, TeamPolicy(fallback=0.7), seed=3, repetitions=60)
    assert not report.gaps
    assert report.identifiable and report.decomposition_complete
    assert isclose(
        report.own_contribution.value + report.peer_contribution.value,
        report.total_difference.value,
    )
    print('mixed history OK', report.total_difference.value,
          report.total_difference.interval)


def test_validation_rejects_bad_records():
    try:
        TeamMember('z1', selected=True, reward=0.5, marginal=0.0)
    except ValueError as exc:
        assert 'positive selection probability' in str(exc)
    else:
        raise AssertionError('zero-probability selection was accepted')

    bad_members = (
        TeamMember('z1', selected=True, reward=0.5, marginal=0.5),
        TeamMember('z2', selected=False, reward=0.5, marginal=0.5),
    )
    try:
        Team('z', bad_members, {'z1': ('z1',), 'z2': ()},
             TeamAssignment(INDEPENDENT))
    except ValueError as exc:
        assert 'itself' in str(exc)
    else:
        raise AssertionError('self-companion was accepted')
    print('validation OK')


if __name__ == '__main__':
    test_independent_full_support()
    test_sparse_history_exposes_rejected_resamples()
    test_fixed_count_gap_reporting()
    test_partial_identifiability_keeps_estimable_total()
    test_mixed_history_classifies_gaps_by_reachability()
    test_validation_rejects_bad_records()
