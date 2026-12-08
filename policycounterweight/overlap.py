from math import fsum

def effective_sample_size(weights):
    weights = tuple(weights)
    peak = max(weights,default=0)
    if peak == 0:
        return 0.0
    scaled = tuple(w/peak for w in weights)
    return fsum(scaled)**2 / fsum(w*w for w in scaled)
