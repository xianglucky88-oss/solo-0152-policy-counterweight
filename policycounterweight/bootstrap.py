from .confidence import bounds
from .diagnostics import summarize
from .estimator import choose
from .resample import draws
from .risk import Risk
from .sample import prepare

def estimate_interval(book, policy, *, method='ips', risk=Risk(), model=None,
                      seed=0, repetitions=100, level=0.95):
    compute = choose(method,model)
    prepared = prepare(book,policy,risk,model)
    if prepared.gaps or summarize(prepared.terms).raw_ess < risk.min_ess:
        raise ValueError('original sample lacks support or overlap')
    values = []
    rejected = 0
    for pick in draws(len(prepared.terms),seed,repetitions):
        sample = tuple(prepared.terms[i] for i in pick)
        if method == 'snips' and not any(term.weight for term in sample):
            rejected += 1
        else:
            values.append(compute(sample))
    return bounds(values,rejected,level)
