import numpy as np
from .distance import dist
from config import WIDTH, HEIGHT, MIN_NODE_DIST, POINT_ATTEMPTS
import math
import random
from dataclasses import dataclass

@dataclass
class PointSet:
    source: np.ndarray
    sink: np.ndarray
    points: np.ndarray  # assignable points
    radius: float

def compute_radius(n, coverage=0.5):

    area_box = math.sqrt(2)

    # radius from coverage requirement
    r_cov = math.sqrt((coverage * area_box) / (math.pi * n))

    # radius from spacing feasibility (centers ≥ 2.5r)
    exclusion_factor = (MIN_NODE_DIST / 2) ** 2
    r_space = math.sqrt(area_box / (exclusion_factor * math.pi * n))

    # choose the smaller one
    r = min(r_cov, r_space)

    return r
    

def poisson_points(n, r):

    min_dist = MIN_NODE_DIST * r
    width = 1
    height = math.sqrt(2)

    cell = min_dist / math.sqrt(2)

    grid_w = int(width / cell) + 1
    grid_h = int(height / cell) + 1

    grid = [[None]*grid_h for _ in range(grid_w)]

    def grid_coords(p):
        return int(p[0]/cell), int(p[1]/cell)

    def neighbors(p):

        gx, gy = grid_coords(p)

        for i in range(max(0,gx-2), min(grid_w,gx+3)):
            for j in range(max(0,gy-2), min(grid_h,gy+3)):
                q = grid[i][j]
                if q is not None:
                    yield q

    def valid(p):

        if not (r <= p[0] <= 1-r):
            return False

        if not (r <= p[1] <= height-r):
            return False

        for q in neighbors(p):
            if np.linalg.norm(p-q) < min_dist:
                return False

        return True


    # anchor points
    source = np.array([r,r])
    sink = np.array([1-r, height-r])

    points = [source, sink]
    active = [source, sink]

    for p in points:
        gx,gy = grid_coords(p)
        grid[gx][gy] = p


    while active and len(points) < n:

        p = random.choice(active)

        found = False

        for _ in range(30):

            angle = random.uniform(0,2*math.pi)
            dist = random.uniform(min_dist, 2*min_dist)

            candidate = p + np.array([
                math.cos(angle)*dist,
                math.sin(angle)*dist
            ])

            if valid(candidate):

                points.append(candidate)
                active.append(candidate)

                gx,gy = grid_coords(candidate)
                grid[gx][gy] = candidate

                found = True
                break

        if not found:
            for i, q in enumerate(active):
                if q is p:
                    active.pop(i)
                    break


    if len(points) < n:
        return None

    return source, sink, np.array(points[2:])

def generate_points(n):

    r = compute_radius(n)

    for _ in range(100):

        result = poisson_points(n, r)

        if result is not None:
            source, sink, points = result
            return PointSet(source, sink, points, r)

        r *= 0.995

    raise RuntimeError("Point generation failed")