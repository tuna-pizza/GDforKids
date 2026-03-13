import matplotlib.pyplot as plt
from render.matplotlib_renderer import draw_graph
from routing.bezier import bezier_points, polyline_to_bezier, sample_bezier
from routing.geometry import polyline

def create_routing_visualizer(graph, radius, update_interval=100):

    plt.ion()
    fig, ax = plt.subplots()

    def callback(layout, routes, step, energy):

        if step % update_interval != 0:
            return

        ax.clear()

        routes_draw = []

        for r in routes:

            pts = polyline(layout, r)

            curves = polyline_to_bezier(pts)

            sampled = []

            for (p0,p1,p2,p3) in curves:

                seg = sample_bezier(p0,p1,p2,p3)

                if sampled:
                    seg = seg[1:]   # avoid duplicates

                sampled.extend(seg)

            routes_draw.append(sampled)

        draw_graph(graph, layout, routes_draw, radius, ax=ax)

        ax.set_title(f"Routing step {step} energy={energy:.2f}")

        fig.canvas.draw_idle()
        fig.canvas.flush_events()
    return callback