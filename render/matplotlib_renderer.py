import math
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import matplotlib.colors as mcolors
from matplotlib.patches import FancyArrowPatch
import numpy as np



def draw_edges(ax, routes):

    for route in routes:

        xs = [p[0] for p in route]
        ys = [p[1] for p in route]

        ax.plot(xs, ys, color="black", linewidth=2, zorder=1)
    
def darker(color, factor=0.6):
    r, g, b = mcolors.to_rgb(color)
    return (r * factor, g * factor, b * factor)

def draw_graph(graph, layout, routes, radius, ax=None):

    if ax is None:
        fig, ax = plt.subplots()

    # --- draw edges ---
    draw_edges(ax, routes)

    # --- draw nodes ---
    n = graph.n

    for node in graph.nodes:

        p = layout.pos(node.id)

        edge_color = darker(node.color)

        circ = Circle(
            p,
            radius,
            facecolor=node.color,
            edgecolor=edge_color,
            linewidth=2,
            zorder=5
        )

        ax.add_patch(circ)

        # --- label ---
        if node.id == 0:
            label = "S"
        elif node.id == n - 1:
            label = "T"
        else:
            label = str(node.id)

        ax.text(
            p[0],
            p[1],
            label,
            ha="center",
            va="center",
            fontsize=9,
            weight="bold",
            color="black",
            zorder=6
        )

    ax.set_aspect("equal")
    margin = 0.5 * radius

    ax.set_xlim(-margin, 1 + margin)
    ax.set_ylim(-margin, np.sqrt(2) + margin)
    ax.invert_yaxis()

    return ax