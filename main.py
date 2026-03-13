import random

from graph.graph import Node, Edge, Graph
from geometry.pointset import generate_points
from graph.layout import Layout
from optimization.annealing import optimize_layout
from routing.edge_router import route_edges
from render.matplotlib_renderer import draw_graph
from utils.crossings import count_crossings
from render.annealing_visualization import create_annealing_visualizer
import matplotlib.pyplot as plt
from optimization.penalties import EnergyModel
from config import SA_TEMPERATURE, SA_COOLING, SA_STEPS, SA_INITIAL_STEPS, INITIAL_TRIALS

def select_best_initial_layout(graph, k=5):

    best_layout = None
    best_energy = float("inf")
    best_pointset = None

    for i in range(k):

        pointset = generate_points(graph.n)

        layout = Layout(graph, pointset)
        r = pointset.radius
        energy_model = EnergyModel(r)

        # short warm-up annealing
        layout = optimize_layout(
            graph,
            layout,
            energy_model,
            steps=SA_INITIAL_STEPS
        )

        e = energy_model.energy(graph, layout)

        print(f"candidate {i}: energy {e:.2f}")

        if e < best_energy:
            best_energy = e
            best_layout = layout
            best_pointset = pointset

    print(f"best candidate energy: {best_energy:.2f}")

    return best_pointset, best_layout

def annealing_visualization(graph):

    import matplotlib.pyplot as plt
    from render.matplotlib_renderer import draw_graph

    plt.ion()
    fig, ax = plt.subplots()

    def callback(layout, step, energy):

        if step % 200 != 0:
            return

        ax.clear()

        # draw straight edges only
        routes = [
            [layout.pos(e.src), layout.pos(e.dst)]
            for e in graph.edges
        ]

        draw_graph(graph, layout, routes, ax=ax)

        ax.set_title(f"Annealing step {step} | crossings={energy}")

        fig.canvas.draw_idle()
        fig.canvas.flush_events()

    return callback

def build_mergesort_graph():

    nodes = []

    blue_nodes = {3, 11, 6}
    yellow_nodes = {7}
    green_nodes = {0, 15}

    for i in range(16):

        if i in blue_nodes:
            color = "blue"
        elif i in yellow_nodes:
            color = "yellow"
        elif i in green_nodes:
            color = "green"
        else:
            color = "orange"

        nodes.append(Node(i, color))

    edge_pairs = [
        (0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),
        (8,6),(6,9),(9,10),(10,11),(11,12),(11,4),
        (12,13),(13,14),(14,3),(3,15)
    ]

    edges = [Edge(a, b) for a, b in edge_pairs]

    return Graph(nodes, edges)

def build_test_graph(n=20, m=40):

    nodes = [Node(i, random.choice(["red","blue","green"])) for i in range(n)]

    edges = []

    for _ in range(m):
        a = random.randrange(n)
        b = random.randrange(n)

        if a != b:
            edges.append(Edge(a,b))

    return Graph(nodes, edges)


def print_points(points):
    print("Generated point set:")
    for i, p in enumerate(points):
        print(f"  point {i}: ({p[0]:.3f}, {p[1]:.3f})")


def print_layout(layout):

    print("Vertex → point assignment:")

    for v, p in enumerate(layout.assignment):
        pos = layout.pos(v)
        print(f"  vertex {v} -> point {p}  ({pos[0]:.3f}, {pos[1]:.3f})")


def print_routes(routes):

    print("Edge routes:")

    for i, r in enumerate(routes):
        coords = " -> ".join(f"({p[0]:.3f},{p[1]:.3f})" for p in r)
        print(f"  edge {i}: {coords}")


def main():

    print("\n=== Phase 1: Build Graph ===")

    graph = build_mergesort_graph()

    print(f"nodes: {graph.n}")
    print(f"edges: {len(graph.edges)}")


    print("\n=== Phase 2+3: Generate Points  ===")
    
    pointset, layout = select_best_initial_layout(graph, k=INITIAL_TRIALS)
    r = pointset.radius


    print_points(pointset.points)
    print_layout(layout)

    crossings = count_crossings(graph, layout)

    print(f"initial crossings: {crossings}")


    print("\n=== Phase 4: Optimize Layout (Simulated Annealing) ===")

    
    callback = create_annealing_visualizer(graph, r)

    energy_model = EnergyModel(r)
    layout = optimize_layout(graph, layout, energy_model, callback, SA_STEPS)

    print(f"optimized crossings: {crossings}")


    print("\n=== Phase 5: Edge Routing ===")

    routes = route_edges(graph, layout, r)

    print_routes(routes)


    print("\n=== Phase 6: Rendering ===")

    plt.ioff()

    fig, ax = plt.subplots()

    draw_graph(graph, layout, routes, pointset.radius, ax=ax)

    plt.show()

    print("Rendering finished.")


if __name__ == "__main__":
    main()