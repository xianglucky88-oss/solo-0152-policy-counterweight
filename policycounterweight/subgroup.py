from collections import defaultdict
from .logbook import Logbook

def groups(book):
    grouped = defaultdict(list)
    for row in book.rows:
        grouped[row.group].append(row)
    return tuple((name,Logbook(grouped[name])) for name in sorted(grouped))
