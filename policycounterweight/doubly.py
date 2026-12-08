from math import fsum

def doubly_robust(terms):
    baseline = fsum(term.model.direct/len(terms) for term in terms)
    residual = fsum(term.weight*(term.model.residual/len(terms)) for term in terms)
    return baseline+residual
