from .doubly import doubly_robust
from .ips import ips
from .snips import snips

METHODS = {'ips': ips, 'snips': snips, 'dr': doubly_robust}

def choose(method, model):
    if method not in METHODS or (method == 'dr' and model is None):
        raise ValueError('unknown method or DR reward model missing')
    return METHODS[method]
