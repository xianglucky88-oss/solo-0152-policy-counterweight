from math import isclose

from policycounterweight import (
    FIXED_COUNT,
    INDEPENDENT,
    Logbook,
    Policy,
    Record,
    Risk,
    Team,
    TeamAssignment,
    TeamLogbook,
    TeamMember,
    TeamPolicy,
    compare,
    evaluate,
    evaluate_teams,
    fit_reward,
)
from policycounterweight.bootstrap import estimate_interval
from policycounterweight.slicing import evaluate_groups


def book():
    return Logbook((Record('a','wet',0,0.8,(0.5,0.5)),Record('b','wet',1,0.4,(0.5,0.5)),
                    Record('c','dry',0,0.6,(0.5,0.5)),Record('d','dry',1,0.1,(0.5,0.5))))


def training_book():
    return Logbook((Record('learn1','wet',0,1.0,(0.5,0.5)),Record('learn2','wet',1,0.0,(0.5,0.5)),
                    Record('learn3','dry',0,0.5,(0.5,0.5)),Record('learn4','dry',1,0.1,(0.5,0.5))))


def preferred():
    return Policy({},fallback=(1,0))


def metrics(report):
    return dict(method=report.method,status=report.status,value=report.value,
                diagnostics=report.diagnostics.__dict__ if report.diagnostics else None)


def ips():
    report = evaluate(book(),preferred())
    assert isclose(report.value,0.7) and report.diagnostics.raw_ess == 2
    return metrics(report)


def snips():
    single = Logbook(book().rows[:3])
    report = evaluate(single,preferred(),method='snips')
    assert isclose(report.value,0.7) and not isclose(evaluate(single,preferred()).value,0.7)
    return metrics(report)


def dr():
    model = fit_reward(training_book())
    report = evaluate(book(),preferred(),method='dr',model=model)
    assert isclose(report.value,0.7)
    return metrics(report)


def support():
    log = Logbook((Record('s','wet',0,0.5,(1,0)),))
    report = evaluate(log,Policy({},fallback=(0.6,0.4)))
    assert report.value is None and report.status == 'missing_support' and report.gaps[0].action == 1
    return {'status': report.status, 'holes': [gap.__dict__ for gap in report.gaps]}


def overlap():
    report = evaluate(book(),preferred(),risk=Risk(min_ess=3,clip=1))
    assert report.value is None and report.status == 'insufficient_overlap' and report.diagnostics.clipped == 2
    return metrics(report)


def clipping():
    log = book()
    report = evaluate(log,preferred(),risk=Risk(clip=0.5))
    assert isclose(report.value,0.175) and report.diagnostics.raw_ess == report.diagnostics.used_ess == 2
    return metrics(report)


def slice():
    result = evaluate_groups(book(),Policy({'wet':(1,0),'dry':(0,1)}))
    assert [key for key,_ in result] == ['dry','wet']
    assert [r.value for _,r in result] == [0.1,0.8]
    return {group: metrics(report) for group,report in result}


def bootstrap():
    first = estimate_interval(book(),preferred(),method='snips',seed=31,repetitions=80)
    second = estimate_interval(book(),preferred(),method='snips',seed=31,repetitions=80)
    assert first == second and first.accepted+first.rejected == 80 and first.rejected > 0
    assert first.lower <= 0.7 <= first.upper
    return first.__dict__


def paired():
    original = Policy({},fallback=(0.5,0.5))
    same = compare(book(),original,original,seed=31,repetitions=80)
    assert same.difference == same.interval.lower == same.interval.upper == 0
    advanced = compare(book(),original,preferred(),seed=31,repetitions=80)
    assert advanced.interval.lower <= advanced.difference <= advanced.interval.upper
    return {'value': advanced.difference,'interval': advanced.interval.__dict__}


def reward_fit():
    trained = fit_reward(training_book())
    assert trained.predict('unknown') == (0.5,0.5) and trained.predict('wet') == (0.75,0.25)
    log = Logbook((training_book().rows[0],))
    try:
        evaluate(log,preferred(),method='dr',model=trained)
    except ValueError:
        return {'default': trained.predict('unknown'), 'training_overlap': 'rejected'}
    raise AssertionError('training example accepted as evaluation example')


def _team(team_key, rows, assignment):
    members = tuple(
        TeamMember(key, selected=bool(selected), reward=reward, marginal=marginal)
        for key, selected, reward, marginal in rows
    )
    keys = tuple(member.key for member in members)
    companions = {key: tuple(peer for peer in keys if peer != key) for key in keys}
    return Team(team_key, members, companions, assignment)


def team_decomposition():
    # Independent two-member teams cover all four (own selection, selected
    # companion) cells; a fixed-count team adds a joint-draw realization.
    independent_assignment = TeamAssignment(INDEPENDENT)
    fixed_assignment = TeamAssignment(FIXED_COUNT, count=1)
    book = TeamLogbook((
        _team('u00', (('u1', 0, 0.31, 0.5), ('u2', 0, 0.29, 0.5)), independent_assignment),
        _team('u01', (('u3', 0, 0.20, 0.5), ('u4', 1, 0.42, 0.5)), independent_assignment),
        _team('u10', (('u5', 1, 0.40, 0.5), ('u6', 0, 0.18, 0.5)), independent_assignment),
        _team('u11', (('u7', 1, 0.10, 0.5), ('u8', 1, 0.12, 0.5)), independent_assignment),
        _team('k1', (('k1a', 1, 0.60, 0.5), ('k1b', 0, 0.30, 0.5)), fixed_assignment),
    ))
    report = evaluate_teams(book, TeamPolicy(fallback=0.7), seed=3, repetitions=80)
    assert report.identifiable and report.decomposition_complete
    assert isclose(
        report.own_contribution.value + report.peer_contribution.value,
        report.total_difference.value,
    )
    interval = report.total_difference.interval
    assert interval.lower <= report.total_difference.value <= interval.upper
    # Fixed-seed, team-level paired resampling is reproducible.
    again = evaluate_teams(book, TeamPolicy(fallback=0.7), seed=3, repetitions=80)
    assert again.total_difference.interval == interval

    def estimand(result):
        return {
            'value': result.value,
            'interval': None if result.interval is None else result.interval.__dict__,
            'blocked_cells': [gap.cell for gap in result.blocked_by],
        }

    return {
        'member_average': {'baseline': report.baseline, 'candidate': report.candidate},
        'arrangements': {name: estimand(result)
                         for name, result in report.arrangements.items()},
        'total_difference': estimand(report.total_difference),
        'own_credited': estimand(report.own_contribution),
        'peer_credited': estimand(report.peer_contribution),
        'interaction': estimand(report.interaction),
        'gaps': [{'cell': gap.cell, 'kind': gap.kind} for gap in report.gaps],
    }


def team_support_gap():
    # A single fixed-count team can never realize all four cells, so the
    # independent candidate policy is not fully identifiable from this history.
    book = TeamLogbook((
        _team('fixed',
              (('f1', 1, 0.70, 1 / 3), ('f2', 0, 0.50, 1 / 3),
               ('f3', 0, 0.60, 1 / 3)),
              TeamAssignment(FIXED_COUNT, count=1)),
    ))
    report = evaluate_teams(book, TeamPolicy(fallback=0.4), seed=11, repetitions=40)
    assert report.total_difference.value is None
    assert report.arrangements['baseline'].value is not None
    return {
        'status': 'blocked',
        'estimable_baseline': report.arrangements['baseline'].value,
        'blocked_cells': [gap.cell for gap in report.total_difference.blocked_by],
        'gap_kinds': {str(gap.cell): gap.kind for gap in report.gaps},
    }
