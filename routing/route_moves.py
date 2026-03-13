import numpy as np
import random
from config import BEND_MIN, BEND_MAX


MIN_CONTROLS = BEND_MIN
MAX_CONTROLS = BEND_MAX


def move_control_point(edge, radius, temperature, width=1.0, height=np.sqrt(2)):

    if len(edge.controls) == 0:
        return

    i = random.randrange(len(edge.controls))

    # temperature-dependent step size
    # large moves early, small moves late
    max_step = 2.0 * radius
    min_step = 0.1 * radius

    step = min_step + (max_step - min_step) * temperature

    dx = random.uniform(-step, step)
    dy = random.uniform(-step, step)

    new_pos = edge.controls[i] + np.array([dx, dy])

    # expanded bounding box
    margin = 0.5 * radius

    xmin = -margin
    xmax = width + margin

    ymin = -margin
    ymax = height + margin

    # clamp
    new_pos[0] = np.clip(new_pos[0], xmin, xmax)
    new_pos[1] = np.clip(new_pos[1], ymin, ymax)

    edge.controls[i] = new_pos


def add_control_point(edge, layout):
    """
    Insert a control point in the middle of a random segment.
    """

    if len(edge.controls) >= MAX_CONTROLS:
        return

    pts = [layout.pos(edge.src)] + edge.controls + [layout.pos(edge.dst)]

    seg = random.randrange(len(pts) - 1)

    a = pts[seg]
    b = pts[seg + 1]

    mid = 0.5 * (a + b)

    edge.controls.insert(seg, mid.copy())


def delete_control_point(edge):
    """
    Remove a random control point.
    """

    if len(edge.controls) <= MIN_CONTROLS:
        return

    i = random.randrange(len(edge.controls))

    edge.controls.pop(i)


def random_move(edge, layout, radius, temperature):
    """
    Select a random move for simulated annealing.
    """

    r = random.random()

    if r < 0.9:
        move_control_point(edge, radius, temperature)

    elif r < 0.95:
        add_control_point(edge, layout)

    else:
        delete_control_point(edge)