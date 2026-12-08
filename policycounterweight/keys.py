def unique_keys(rows):
    keys = frozenset(row.key for row in rows)
    if len(keys) != len(rows):
        raise ValueError('duplicate record identity')
    return keys
