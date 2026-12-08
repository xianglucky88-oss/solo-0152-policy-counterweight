from math import floor

def quantile(ordered, p):
    if not ordered or not 0 <= p <= 1:
        raise ValueError('invalid quantile')
    index = (len(ordered)-1)*p
    lower = floor(index)
    upper = min(lower+1,len(ordered)-1)
    fraction = index-lower
    return (1-fraction)*ordered[lower]+fraction*ordered[upper]
