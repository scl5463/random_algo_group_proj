from collections import Counter

from graph_coloring.adversaries.adversaries import yes_man, no_man, majority_man
from graph_coloring.generators.semi_random.semi_random_graph import gs_npk, gs_b_npk


def test_adaptive_adversary():
    def generator(n, p, k):
        return gs_b_npk(n, p, k, adversary=majority_man)

    test_structure(generator)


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


def test_partitions():
    n = 100
    k = 3

    g1 = gs_npk(n, 0.1, k)
    g2 = gs_b_npk(n, 0.1, k)

    sizes1 = Counter(g1.vertex_colors.values())
    sizes2 = Counter(g2.vertex_colors.values())

    print("General partition:", dict(sizes1))
    print("Balanced partition:", dict(sizes2))

    assert len(sizes2) == k
    assert max(sizes2.values()) - min(sizes2.values()) <= 1


def test_edge_reversal():
    n = 12
    k = 3

    assert len(gs_b_npk(n, 0, k, adversary=yes_man).edges) == 48

    assert len(gs_b_npk(n, 1, k, adversary=yes_man).edges) == 0

    assert len(gs_b_npk(n, 0, k, adversary=no_man).edges) == 0

    assert len(gs_b_npk(n, 1, k, adversary=no_man).edges) == 48

    print("Edge reversal tests passed")


def test_majority_man():
    degrees = {0: 8, 1: 6, 2: 2, 3: 0}

    # Average graph degree = 4

    # Pair average = 7, above average
    assert majority_man(0.5, 0, 1, degrees) is True

    # Pair average = 1, below average
    assert majority_man(0.5, 2, 3, degrees) is False

    # Pair average = 4, equal to average
    assert majority_man(1, 0, 3, degrees) is True
    assert majority_man(0, 0, 3, degrees) is False

    print("majority_man decision test passed")


if __name__ == "__main__":
    test_structure(gs_npk)
    test_structure(gs_b_npk)
    test_partitions()
    test_edge_reversal()
    test_majority_man()
