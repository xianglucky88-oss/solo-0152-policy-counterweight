"""Cell probabilities under historical mechanisms and counterfactual schemes.

Two historical mechanisms are supported:

* independent member draws (each member selected with its recorded marginal);
* exactly ``k`` of the ``n`` team members drawn uniformly, which induces
  hypergeometric companion counts.

The comparison schemes always use independent per-member Bernoulli draws with
explicitly registered probabilities.  For a member with marginal ``p`` and
registered companions whose marginals are ``q_1, ..., q_m`` the cell
probabilities ``Pr(X=x, Y=y)`` are products of binomial generating
polynomials.  Under the fixed-count mechanism they follow a hypergeometric law.
"""
from math import comb


def historical_marginal(team, member):
    """Marginal selection probability implied by the recorded mechanism."""
    if team.assignment.independent:
        return member.marginal
    return team.assignment.count / team.size


def independent_cell_probabilities(own_p, companion_p):
    """Joint cell masses for independent Bernoulli draws."""
    # Distribution of the number Y of selected companions.
    companion_mass = {0: 1.0}
    for q in companion_p:
        updated = dict(companion_mass)
        companion_mass = {y: 0.0 for y in range(len(updated) + 1)}
        for y, mass in updated.items():
            companion_mass[y] += mass * (1 - q)
            companion_mass[y + 1] += mass * q
    return {
        (0, y): (1 - own_p) * mass for y, mass in companion_mass.items()
    } | {
        (1, y): own_p * mass for y, mass in companion_mass.items()
    }


def fixed_cell_probabilities(team, own_marginal, companion_keys):
    """Joint cell masses for the uniform fixed-count draw (hypergeometric)."""
    n = team.size
    k = team.assignment.count
    m = len(companion_keys)
    other = n - 1 - m
    result = {}
    for x in (0, 1):
        remaining_slots = k - x
        denominator = comb(n - 1, k - x)
        for y in range(m + 1):
            z = remaining_slots - y
            if z < 0 or z > other or y > m or not 0 <= remaining_slots <= n - 1:
                mass = 0.0
            else:
                mass = comb(m, y) * comb(other, z) / denominator
            result[(x, y)] = (own_marginal if x else 1 - own_marginal) * mass
    return result


def reachable_cells(team, member_key):
    """Cells with positive probability under the team's recorded mechanism."""
    peers = len(team.companions[member_key])
    if team.assignment.independent:
        return frozenset((x, y) for x in (0, 1) for y in range(peers + 1))
    count = team.assignment.count
    size = team.size
    result = set()
    for x in (0, 1):
        low = max(0, count - x - (size - 1 - peers))
        high = min(peers, count - x)
        for y in range(low, high + 1):
            result.add((x, y))
    return frozenset(result)
