from math import fsum

def ips(terms):
    return fsum(term.weight * (term.observed/len(terms)) for term in terms)
