from math import fsum, isfinite

def distribution(values):
    vector = tuple(map(float,values))
    if (not vector or any(not isfinite(v) or not 0 <= v <= 1 for v in vector)
            or abs(fsum(vector)-1) > 1e-12):
        raise ValueError('expected a finite probability distribution')
    return vector
