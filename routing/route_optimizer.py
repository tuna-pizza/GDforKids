import random
import math
from routing.route_moves import random_move
from config import SA2_TEMPERATURE, SA2_COOLING, SA2_STEPS


def optimize_routes(graph, layout, routes, radius, energy_model,
                    steps=5000, callback=None):

    current_energy = energy_model.energy(graph, layout, routes, 1.0)

    temperature = SA2_TEMPERATURE

    for step in range(SA2_STEPS):

        r = random.choice(routes)

        old_controls = [c.copy() for c in r.controls]

        random_move(r, layout, radius, temperature)

        new_energy = energy_model.energy(graph, layout, routes, temperature)

        delta = new_energy - current_energy

        accept = False

        if delta <= 0:
            accept = True
        else:
            if random.random() < math.exp(-delta / temperature):
                accept = True

        if accept:
            current_energy = new_energy
        else:
            r.controls = old_controls

        temperature *= SA2_COOLING

        # --- visualization hook ---
        if callback is not None:
            callback(layout, routes, step, current_energy)

    return routes