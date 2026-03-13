import numpy as np
from config import W_SHARP, W_NODE, W_MONO, W_CURVE, W_BENDS, W_EDGE_DIST, BEND_MIN, BEND_MAX, W_GEODESIC, W_SHORT, W_PROPER_CROSS, W_BOUNDARY
from routing.geometry import point_segment_distance, polyline, segment_segment_distance
from routing.geometry import segments_intersect

def boundary_penalty(graph, layout, routes, radius):

    penalty = 0

    xmin = 0
    xmax = 1

    ymin = 0
    ymax = np.sqrt(2)

    for r in routes:

        pts = polyline(layout, r)

        for p in pts:

            x, y = p

            if x < xmin:
                penalty += (xmin - x)

            if x > xmax:
                penalty += (x - xmax)

            if y < ymin:
                penalty += (ymin - y)

            if y > ymax:
                penalty += (y - ymax)

    return penalty

def crossing_penalty(graph, layout, routes):

    penalty = 0

    for i in range(len(routes)):

        pts1 = polyline(layout, routes[i])

        for j in range(i+1, len(routes)):

            pts2 = polyline(layout, routes[j])

            for k in range(len(pts1)-1):

                a = pts1[k]
                b = pts1[k+1]

                for l in range(len(pts2)-1):

                    c = pts2[l]
                    d = pts2[l+1]

                    if segments_intersect(a, b, c, d):

                        penalty += 1

    return penalty

def edge_proximity_penalty(routes, layout, clearance):

    penalty = 0

    for i in range(len(routes)):

        pts1 = polyline(layout, routes[i])

        for j in range(i+1, len(routes)):

            pts2 = polyline(layout, routes[j])

            for k in range(len(pts1)-1):

                a = pts1[k]
                b = pts1[k+1]

                for l in range(len(pts2)-1):

                    c = pts2[l]
                    d = pts2[l+1]

                    dist = segment_segment_distance(a, b, c, d)

                    if dist < clearance:

                        penalty += (clearance - dist)
    
    return penalty

def sharp_bend_penalty(graph, layout, routes):

    penalty = 0
    theta_max = np.pi / 2     # 90°

    for r in routes:

        pts = polyline(layout, r)

        for i in range(1, len(pts)-1):

            v1 = pts[i] - pts[i-1]
            v2 = pts[i+1] - pts[i]

            n1 = np.linalg.norm(v1)
            n2 = np.linalg.norm(v2)

            if n1 < 1e-9 or n2 < 1e-9:
                continue

            v1 /= n1
            v2 /= n2

            angle = np.arccos(np.clip(np.dot(v1,v2), -1, 1))

            if angle > theta_max:
                penalty += (angle - theta_max)**2

    return penalty

def bend_count_penalty(routes, temperature):

    penalty = 0

    k_min = BEND_MIN
    k_max = BEND_MAX

    k_target = k_max * temperature + k_min * (1 - temperature)

    for r in routes:

        k = len(r.controls)

        penalty += abs(k - k_target)

    return penalty

def node_overlap_penalty(graph, layout, routes, radius):

    penalty = 0

    for r in routes:

        pts = polyline(layout, r)

        for node in graph.nodes:

            if node.id in (r.src, r.dst):
                continue

            p = layout.pos(node.id)

            for i in range(len(pts) - 1):

                d = point_segment_distance(p, pts[i], pts[i+1])

                if d < 1.1*radius:
                    penalty += (1.1*radius - d)

    return penalty


def monotonicity_penalty(graph, layout, routes):

    penalty = 0

    for r in routes:

        pts = polyline(layout, r)

        for i in range(len(pts)-1):

            if pts[i].shape != (2,) or pts[i+1].shape != (2,):
                continue

            dy = pts[i+1][1] - pts[i][1]

            if dy < 0:
                penalty += -dy

    return penalty


def curvature_penalty(graph, layout, routes):

    penalty = 0
    target = np.pi / 6

    for r in routes:

        pts = polyline(layout, r)

        for i in range(1, len(pts) - 1):

            v1 = pts[i] - pts[i-1]
            v2 = pts[i+1] - pts[i]

            n1 = np.linalg.norm(v1)
            n2 = np.linalg.norm(v2)

            if n1 < 1e-9 or n2 < 1e-9:
                continue

            v1 /= n1
            v2 /= n2

            angle = np.arccos(np.clip(np.dot(v1, v2), -1, 1))

            penalty += abs(angle - target)

    return penalty
    
def geodesic_exit_penalty(graph, layout, routes):

    penalty = 0

    for r in routes:

        pts = polyline(layout, r)

        if len(pts) < 2:
            continue

        src = pts[0]
        p1  = pts[1]
        dst = pts[-1]

        g = dst - src
        v = p1 - src

        ng = np.linalg.norm(g)
        nv = np.linalg.norm(v)

        if ng < 1e-9 or nv < 1e-9:
            continue

        g /= ng
        v /= nv

        angle = np.arccos(np.clip(np.dot(g,v), -1, 1))

        penalty += angle**2

    return penalty
    
def short_segment_penalty(graph, layout, routes, radius):

    penalty = 0

    threshold = 0.5 * radius

    for r in routes:

        pts = polyline(layout, r)

        for i in range(len(pts)-1):

            seg = pts[i+1] - pts[i]
            length = np.linalg.norm(seg)

            if length < threshold:
                penalty += (threshold - length)

    return penalty
    
class RoutingEnergyModel:

    def __init__(self,r):
        self.w_node = W_NODE
        self.w_mono = W_MONO
        self.w_curve = W_CURVE
        self.w_bends = W_BENDS
        self.w_edge = W_EDGE_DIST
        self.w_sharp = W_SHARP
        self.w_geodesic = W_GEODESIC
        self.w_short = W_SHORT
        self.w_proper_cross = W_PROPER_CROSS
        self.w_boundary = W_BOUNDARY
        self.radius = r


    def energy(self, graph, layout, routes, temperature):

        e = 0
        clearance = 0.3 * self.radius

        e += self.w_node * node_overlap_penalty(graph, layout, routes, self.radius)
        e += self.w_mono * monotonicity_penalty(graph, layout, routes)
        e += self.w_curve * curvature_penalty(graph, layout, routes)
        e += self.w_bends * bend_count_penalty(routes, temperature)
        e += self.w_edge * edge_proximity_penalty(routes, layout, clearance)
        e += self.w_sharp * sharp_bend_penalty(graph, layout, routes)
        e += self.w_geodesic * geodesic_exit_penalty(graph, layout, routes)
        e += self.w_short * short_segment_penalty(graph, layout, routes, self.radius)
        e += self.w_proper_cross * crossing_penalty(graph, layout, routes)
        e += self.w_boundary * boundary_penalty(graph, layout, routes, self.radius)
        return e