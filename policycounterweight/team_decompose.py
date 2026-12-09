"""Estimand definitions as linear combinations of the four arrangements.

Decomposition rule required by the brief:

* changing only the member's own opportunity is credited to the member;
* changing only the companions' opportunities is credited to the companions;
* any extra gain or loss appearing only under the joint change is an
  interaction, split equally between the two sides.

With arrangement means ``b`` (baseline), ``o`` (own changed), ``p`` (peers
changed) and ``c`` (candidate) the contributions are::

    own         = o - b
    peer        = p - b
    interaction = c - o - p + b          # split in half for each side
    total       = c - b

Every quantity is a linear combination of the four arrangement means.
"""
from .team_arrangements import BASELINE, CANDIDATE, OWN_CHANGED, PEERS_CHANGED

# Coefficients over (baseline, own_changed, peers_changed, candidate).
ESTIMANDS = {
    BASELINE: (1.0, 0.0, 0.0, 0.0),
    OWN_CHANGED: (0.0, 1.0, 0.0, 0.0),
    PEERS_CHANGED: (0.0, 0.0, 1.0, 0.0),
    CANDIDATE: (0.0, 0.0, 0.0, 1.0),
    'own_effect': (-1.0, 1.0, 0.0, 0.0),
    'peer_effect': (-1.0, 0.0, 1.0, 0.0),
    'interaction': (1.0, -1.0, -1.0, 1.0),
    'total_difference': (-1.0, 0.0, 0.0, 1.0),
}

ARRANGEMENT_ORDER = (BASELINE, OWN_CHANGED, PEERS_CHANGED, CANDIDATE)


def cell_coefficients(probabilities, name):
    """Aggregate cell-level coefficients for one estimand and one member."""
    weights = ESTIMANDS[name]
    combined = {}
    for weight, arrangement in zip(weights, ARRANGEMENT_ORDER):
        if weight == 0:
            continue
        for cell, probability in probabilities[arrangement].items():
            combined[cell] = combined.get(cell, 0.0) + weight * probability
    return combined


def required_cells(probabilities, name):
    """Cells whose reward means must be observed to estimate ``name``."""
    return frozenset(
        cell for cell, coefficient in cell_coefficients(probabilities, name).items()
        if abs(coefficient) > 1e-15
    )
