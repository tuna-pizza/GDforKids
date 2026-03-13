import numpy as np

def segments_intersect(a, b, c, d):

    def orient(p, q, r):
        return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])

    o1 = orient(a, b, c)
    o2 = orient(a, b, d)
    o3 = orient(c, d, a)
    o4 = orient(c, d, b)

    return (o1*o2 < 0) and (o3*o4 < 0)

def point_segment_distance(p, a, b):

    ab = b - a
    denom = np.dot(ab, ab)

    if denom < 1e-12:
        return np.linalg.norm(p - a)

    t = np.dot(p - a, ab) / denom

    # clamp to segment
    t = np.clip(t, 0.0, 1.0)

    proj = a + t * ab

    return np.linalg.norm(p - proj)


def polyline(layout, edge):

    pts = [np.asarray(layout.pos(edge.src))]

    for c in edge.controls:
        pts.append(np.asarray(c))

    pts.append(np.asarray(layout.pos(edge.dst)))

    return pts
    
def edge_polyline(layout, routed_edge):

    a = layout.pos(routed_edge.src)
    b = layout.pos(routed_edge.dst)
    c = routed_edge.control

    return [a, c, b]
    
def segment_segment_distance(a, b, c, d):

    # approximate using endpoint projections
    return min(
        point_segment_distance(a, c, d),
        point_segment_distance(b, c, d),
        point_segment_distance(c, a, b),
        point_segment_distance(d, a, b)
    )