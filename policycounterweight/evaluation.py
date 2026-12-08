from .diagnostics import summarize
from .estimator import choose
from .report import Evaluation
from .risk import Risk
from .sample import prepare

def evaluate(book, policy, *, method='ips', risk=Risk(), model=None):
    estimator = choose(method,model)
    prepared = prepare(book,policy,risk,model)
    if prepared.gaps:
        return Evaluation(method,'missing_support',None,None,prepared.gaps)
    diagnostics = summarize(prepared.terms)
    if diagnostics.raw_ess < risk.min_ess:
        return Evaluation(method,'insufficient_overlap',None,diagnostics)
    return Evaluation(method,'estimated',estimator(prepared.terms),diagnostics)
