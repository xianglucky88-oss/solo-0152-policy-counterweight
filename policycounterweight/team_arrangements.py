"""The four counterfactual arrangements used in the decomposition.

For member ``i`` let ``p_i`` be the own marginal under the historical (original)
mechanism and ``q_i`` the independent opportunity registered by the comparison
policy.  Four arrangements keep the team assignment structure but swap which
marginals feed each side:

* ``baseline``      : own ``p_i``, companions ``p_j`` (original scheme);
* ``own_changed``   : own ``q_i``, companions ``p_j``;
* ``peers_changed`` : own ``p_i``, companions ``q_j``;
* ``candidate``     : own ``q_i``, companions ``q_j`` (new scheme).

Under a historical fixed-count draw the baseline arrangement reproduces the
recorded hypergeometric law; the changed arrangements are independent draws.
"""
from .team_mechanism import (
    fixed_cell_probabilities,
    historical_marginal,
    independent_cell_probabilities,
)

BASELINE = 'baseline'
OWN_CHANGED = 'own_changed'
PEERS_CHANGED = 'peers_changed'
CANDIDATE = 'candidate'
ARRANGEMENTS = (BASELINE, OWN_CHANGED, PEERS_CHANGED, CANDIDATE)


def _marginal_sources(team, policy):
    old = {member.key: historical_marginal(team, member) for member in team.members}
    new = {member.key: policy.probability(member.key) for member in team.members}
    return old, new


def build_arrangements(team, policy):
    """Return ``{member_key: {arrangement_name: cell_probabilities}}``."""
    old, new = _marginal_sources(team, policy)
    result = {}
    fixed = not team.assignment.independent
    for member in team.members:
        key = member.key
        peers = team.companions[key]
        old_own, new_own = old[key], new[key]
        old_peers = tuple(old[peer] for peer in peers)
        new_peers = tuple(new[peer] for peer in peers)
        if fixed:
            baseline = fixed_cell_probabilities(team, old_own, peers)
        else:
            baseline = independent_cell_probabilities(old_own, old_peers)
        result[key] = {
            BASELINE: baseline,
            OWN_CHANGED: independent_cell_probabilities(new_own, old_peers),
            PEERS_CHANGED: independent_cell_probabilities(old_own, new_peers),
            CANDIDATE: independent_cell_probabilities(new_own, new_peers),
        }
    return result
