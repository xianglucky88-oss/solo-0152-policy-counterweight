from math import fsum

def snips(terms):
    maximum = max(term.weight for term in terms)
    if maximum == 0:
        raise ValueError('SNIPS denominator is zero')
    pairs = tuple((term.weight/maximum, term.observed) for term in terms)
    return fsum(weight*reward for weight,reward in pairs)/fsum(weight for weight,_ in pairs)
