from geometry.distance import segment_intersect


def count_crossings(graph, layout):

    crossings = 0

    edges = graph.edges

    for i in range(len(edges)):
        e1 = edges[i]

        p1 = layout.pos(e1.src)
        p2 = layout.pos(e1.dst)

        for j in range(i+1, len(edges)):
            e2 = edges[j]

            if len({e1.src, e1.dst, e2.src, e2.dst}) < 4:
                continue

            p3 = layout.pos(e2.src)
            p4 = layout.pos(e2.dst)

            if segment_intersect(p1,p2,p3,p4):
                crossings += 1

    return crossings