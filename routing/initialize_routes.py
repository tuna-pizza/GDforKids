import numpy as np
from routing.routed_edge import RoutedEdge


def initialize_routes(graph, layout):

    routes = []

    for e in graph.edges:

        a = layout.pos(e.src)
        b = layout.pos(e.dst)

        midpoint = (a + b) / 2

        routes.append(
            RoutedEdge(e.src, e.dst, [midpoint.copy()])
        )

    return routes