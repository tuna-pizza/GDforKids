import numpy as np
from config import W_CROSSING, W_LENGTH, W_COLOR, W_ANGLE, W_FLOW, W_CLEAR

def point_segment_distance(p, a, b):

    import numpy as np

    ab = b - a
    t = np.dot(p-a, ab) / np.dot(ab, ab)

    t = max(0, min(1, t))

    proj = a + t * ab

    return np.linalg.norm(p - proj)

def crossing_penalty(graph, layout):

    from utils.crossings import count_crossings

    return count_crossings(graph, layout)



def edge_length_penalty(graph, layout):

    total = 0

    for e in graph.edges:

        p1 = layout.pos(e.src)
        p2 = layout.pos(e.dst)

        total += np.linalg.norm(p1 - p2)

    return total
    
def color_distribution_penalty(graph, layout):

    penalty = 0

    nodes = graph.nodes

    for i in range(len(nodes)):
        for j in range(i+1, len(nodes)):

            if nodes[i].color != nodes[j].color:
                continue

            p1 = layout.pos(nodes[i].id)
            p2 = layout.pos(nodes[j].id)

            d = np.linalg.norm(p1 - p2)

            penalty += 1 / (d + 1e-6)

    return penalty
    
def angle_penalty(graph, layout):

    penalty = 0

    adj = {}

    for e in graph.edges:
        adj.setdefault(e.src, []).append(e.dst)

    for v, nbrs in adj.items():

        if len(nbrs) < 2:
            continue

        center = layout.pos(v)

        vecs = []

        for u in nbrs:
            vec = layout.pos(u) - center
            vecs.append(vec / np.linalg.norm(vec))

        for i in range(len(vecs)):
            for j in range(i+1, len(vecs)):

                dot = np.clip(np.dot(vecs[i], vecs[j]), -1, 1)
                angle = np.arccos(dot)

                penalty += 1 / (angle + 1e-3)

    return penalty
    
def downward_edge_penalty(graph, layout):

    penalty = 0

    for e in graph.edges:

        p1 = layout.pos(e.src)
        p2 = layout.pos(e.dst)

        dy = p2[1] - p1[1]

        if dy <= 0:
            penalty += 1
        else:
            penalty += 0.2 / dy

    return penalty
    
def edge_node_overlap_penalty(graph, layout, radius):

    penalty = 0

    for e in graph.edges:

        a = layout.pos(e.src)
        b = layout.pos(e.dst)

        for node in graph.nodes:

            if node.id in (e.src, e.dst):
                continue

            p = layout.pos(node.id)

            d = point_segment_distance(p, a, b)

            if d < 2 * radius:
                penalty += (2*radius - d)

    return penalty
    
class EnergyModel:

    def __init__(self, r):

        self.w_cross = W_CROSSING
        self.w_length = W_LENGTH
        self.w_color = W_COLOR
        self.w_angle = W_ANGLE
        self.w_flow = W_FLOW
        self.w_clear = W_CLEAR
        self.radius = r

    def energy(self, graph, layout):

        e = 0

        e += self.w_cross * crossing_penalty(graph, layout)
        e += self.w_length * edge_length_penalty(graph, layout)
        e += self.w_color * color_distribution_penalty(graph, layout)
        e += self.w_angle * angle_penalty(graph, layout)
        e += self.w_flow * downward_edge_penalty(graph, layout)
        e += self.w_clear * edge_node_overlap_penalty(graph, layout, self.radius)

        return e