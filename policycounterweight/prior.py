from math import isfinite

def smooth(observed_sum, count, strength, center):
    return (observed_sum+strength*center)/(count+strength)

def validate_prior(strength, center):
    if not isfinite(strength) or strength <= 0 or not 0 <= center <= 1:
        raise ValueError('invalid reward prior')
