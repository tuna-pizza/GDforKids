import matplotlib.pyplot as plt
from render.matplotlib_renderer import draw_graph


def create_annealing_visualizer(graph, radius, update_interval=200):

    import matplotlib.pyplot as plt
    from render.matplotlib_renderer import draw_graph

    plt.ion()
    fig, ax = plt.subplots()

    def callback(layout, step, energy):

        if step % update_interval != 0:
            return

        ax.clear()

        routes = [
            [layout.pos(e.src), layout.pos(e.dst)]
            for e in graph.edges
        ]

        draw_graph(graph, layout, routes, radius, ax=ax)

        ax.set_title(f"Annealing step {step} | crossings={energy}")

        fig.canvas.draw_idle()
        fig.canvas.flush_events()

    return callback