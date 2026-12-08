from .evaluation import evaluate
from .subgroup import groups

def evaluate_groups(book, policy, **options):
    return tuple((name,evaluate(group,policy,**options)) for name,group in groups(book))
