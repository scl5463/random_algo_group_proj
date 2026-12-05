from collections import Counter

from adversaries.adversaries import yes_man, no_man, probabilistic_man
from graph_coloring.generators.semi_random.semi_random_graph import gs_npk, gs_b_npk


def test_structure(generator):
    n = 100
    k = 3
    p = 0.1

    g = generator(n, p, k)

    # Correct number of vertices
    assert len(g.vertices) == n

    # Every vertex has a valid color
    assert all(g.get_vertex_color(v) in range(k) for v in g.vertices)

    # No edges between vertices of the same color
    assert all(g.get_vertex_color(u) != g.get_vertex_color(v) for u, v in g.edges)

    # No self-loops
    assert all(u != v for u, v in g.edges)

    # No duplicate undirected edges
    assert len(g.edges) == len({tuple(sorted(edge)) for edge in g.edges})

    print(generator.__name__, "structure test passed")


test_structure(gs_npk)
test_structure(gs_b_npk)
