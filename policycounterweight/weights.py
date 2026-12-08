from math import isfinite

def importance(row, target):
    value = target[row.action] / row.logging[row.action]
    if not isfinite(value):
        raise ValueError('importance weight exceeds numerical range')
    return value

def restrict(weight, threshold):
    return weight if threshold is None else min(weight,threshold)
