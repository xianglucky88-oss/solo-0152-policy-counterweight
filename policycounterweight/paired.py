from .confidence import bounds
from .contrast import Contrast
from .diagnostics import summarize
from .estimator import choose
from .resample import draws
from .risk import Risk
from .sample import prepare

def compare(book, baseline, candidate, *, method='ips', model=None, risk=Risk(),
            seed=0, repetitions=100, level=0.95):
    estimate = choose(method,model)
    old,new = (prepare(book,policy,risk,model) for policy in (baseline,candidate))
    for prepared in (old,new):
        if prepared.gaps or summarize(prepared.terms).raw_ess < risk.min_ess:
            raise ValueError('paired comparison requires overlap for both policies')
    base_value = estimate(old.terms)
    new_value = estimate(new.terms)
    samples = []
    skipped = 0
    for pick in draws(len(book.rows),seed,repetitions):
        left = tuple(old.terms[i] for i in pick)
        right = tuple(new.terms[i] for i in pick)
        if method == 'snips' and any(not any(term.weight for term in side) for side in (left,right)):
            skipped += 1
        else:
            samples.append(estimate(right)-estimate(left))
    return Contrast(base_value,new_value,new_value-base_value,bounds(samples,skipped,level))
