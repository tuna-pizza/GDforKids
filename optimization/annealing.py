import random
import math
from utils.crossings import count_crossings
from .moves import swap_move, k_permutation
from config import SA_TEMPERATURE, SA_COOLING, SA_STEPS

def optimize_layout(graph, layout, energy_model, callback=None, steps=SA_STEPS):

    current = layout
    current_energy = energy_model.energy(graph, current)

    best = current.copy()
    best_energy = current_energy

    T = SA_TEMPERATURE

    for step in range(steps):

        new_layout = current.copy()

        if random.random() < 0.7:
            swap_move(new_layout)
        else:
            k_permutation(new_layout)

        new_energy = energy_model.energy(graph, new_layout)

        delta = new_energy - current_energy

        if delta < 0 or random.random() < math.exp(-delta/T):

            current = new_layout
            current_energy = new_energy

            if new_energy < best_energy:
                best = new_layout
                best_energy = new_energy

        T *= SA_COOLING

        if callback and step % 200 == 0:
            callback(best, step, best_energy)

    return best