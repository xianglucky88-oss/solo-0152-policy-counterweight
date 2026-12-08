from random import Random

def draws(length, seed, repetitions):
    if type(repetitions) is not int or repetitions < 2 or length < 1 or type(seed) is not int:
        raise ValueError('invalid bootstrap settings')
    random = Random(seed)
    for _ in range(repetitions):
        yield tuple(random.randrange(length) for _ in range(length))
