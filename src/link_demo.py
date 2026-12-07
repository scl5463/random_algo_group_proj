import networkx as nx
import matplotlib.pyplot as plt
import gcol

from graph_coloring.graph.graph import Graph
from graph_coloring.generators.semi_random.semi_random_graph import gs_npk
from graph_coloring.algorithms.link.link import link

# demo code for Link


def create_demo_graph() -> Graph:
    # create a small NON-random graph for demo purposes
    
    # this graph will have 9 vertices and 3 color classes
    # vertices in the same color class will not be connected directly
    # however, the overall graph should be densely connected
    vertices = list(range(9))

    edges = [
        # connections between colors 0 and 1
        (0, 3), (0, 4),
        (1, 3), (1, 5),
        (2, 4), (2, 5),

        # connections between colors 0 and 2
        (0, 6), (0, 7),
        (1, 6), (1, 8),
        (2, 7), (2, 8),

        # connections between colors 1 and 2
        (3, 6), (3, 8),
        (4, 7), (4, 8),
        (5, 6), (5, 7)
    ]

    graph = Graph(vertices, edges)

    # manually set original colors
    planted_colors = {
        0:0, 1:0, 2:0,
        3:1, 4:1, 5:1,
        6:2, 7:2, 8:2
    }
    for vertex, color in planted_colors.items():
        graph.set_vertex_color(vertex, color)

    return graph



def show_coloring(graph, coloring):
    # code for this function is AI-modified to support showing the two graphs side-by-side
    if coloring is None:
        return

    G = graph.get_networkx_graph()
    pos = nx.spring_layout(G, seed=1)
    # Save original coloring
    original_colors = graph.vertex_colors.copy()

    # Set up side-by-side plots
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Draw original coloring
    nx.draw_networkx(
        G,
        pos=pos,
        ax=axes[0],
        with_labels=True,
        node_color=gcol.get_node_colors(G, original_colors),
        node_size=500
    )
    axes[0].set_title("Original Coloring")
    axes[0].axis("off")

    # Draw recovered coloring
    nx.draw_networkx(
        G,
        pos=pos,
        ax=axes[1],
        with_labels=True,
        node_color=gcol.get_node_colors(G, coloring),
        node_size=500
    )
    axes[1].set_title("Recovered Coloring")
    axes[1].axis("off")

    plt.tight_layout()
    plt.show()



def run_link(n: int, p: float, k: int, detailed_output=False):
    graph = gs_npk(n, p, k)
    coloring = link(graph, k, detailed_output)
    if coloring is None:
        print("Link failed :(")
    else:
        print("Link succeeded :D")
        show_coloring(graph, coloring)


def main():
    print("Starting demo...")

    p = 0.1

    print("\nExample #1")
    n = 9
    k = 3
    graph = create_demo_graph()
    coloring = link(graph, k, print_h=True)
    show_coloring(graph, coloring)

    print("\nExample #2")
    # small semi-randomly generated graph
    # so we can start by actually seeing visually what's happening
    n = 30
    k = 3
    run_link(n, p, k)

    print("\nExample #3")
    # ramp up the n!
    # comparing different k values
    # starting with ones likely to succeed
    n = 100
    for k in [3, 4, 5]:
        print(f"\tNumber of colors: {k}")
        run_link(n, p, k)

    print("\nExample #4")
    # now let's look at an example with low success probability
    # link is likely to fail with 6 color classes and only 100 vertices
    # however we can confirm that the alg attempted a valid coloring
    n = 100
    k = 6
    run_link(n, p, k, detailed_output=True)
    # hang on user input before proceeding to example 5
    _ = input("Proceed to next example?: ")

    print("\nExample #5")
    # keep k=6, but try increasing n
    # continue to examine the detailed output for validity proof
    n = 200
    k = 6
    run_link(n, p, k, detailed_output=True)


if __name__ == "__main__":
    main()