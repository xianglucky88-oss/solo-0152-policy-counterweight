from collections import defaultdict
from math import fsum

def cells(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row.group,row.action)].append(row.reward)
    return {key:(fsum(values),len(values)) for key,values in grouped.items()}
