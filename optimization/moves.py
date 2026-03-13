import random


def swap_move(layout):
    n = len(layout.assignment)

    a, b = random.sample(range(n), 2)

    layout.assignment[a], layout.assignment[b] = \
        layout.assignment[b], layout.assignment[a]

def k_permutation(layout, k=3):

    n = len(layout.assignment)

    if k > n:
        k = n

    idx = random.sample(range(n), k)

    values = [layout.assignment[i] for i in idx]

    random.shuffle(values)

    for i, v in zip(idx, values):
        layout.assignment[i] = v