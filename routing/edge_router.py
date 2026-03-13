import numpy as np

from routing.initialize_routes import initialize_routes
from routing.route_optimizer import optimize_routes
from routing.route_energy import RoutingEnergyModel
from routing.geometry import polyline
from render.routing_visualization import create_routing_visualizer
from routing.bezier import polyline_to_bezier, sample_bezier

def route_edges(graph, layout, radius):

    # initialize routes
    routed = initialize_routes(graph, layout)

    # create energy model
    energy_model = RoutingEnergyModel(radius)

    # visualization callback
    visualizer = create_routing_visualizer(graph, radius)

    # optimize control points
    routed = optimize_routes(
        graph,
        layout,
        routed,
        radius,
        energy_model,
        callback=visualizer
    )

    # convert to drawable polylines
    routes = []

    for r in routed:

        pts = polyline(layout, r)

        curves = polyline_to_bezier(pts)

        sampled = []

        for p0, p1, p2, p3 in curves:

            seg = sample_bezier(p0, p1, p2, p3, n=20)

            if sampled:
                seg = seg[1:]  # avoid duplicate points

            sampled.extend(seg)

        routes.append(sampled)

    return routes