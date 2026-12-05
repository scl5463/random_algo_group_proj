import random

from graph_coloring.adversaries.adversaries import probabilistic_man, yes_man
from graph_coloring.graph.graph import Graph


def gen_graph(n, p, colors, adversary, q):
    rng = random.Random()
    vertices = list(range(n))
    edges = []
    # for each pair of vertices ( in different color classes ), adversary decide if pair gets
    # an edge in graph and then chooses to reverse it with
    # probability p

    for u in range(n):
        for v in range(u + 1, n):
            if colors[u] == colors[v]:
                continue
            decision = adversary(q)
            if rng.random() < p:
                decision = not decision
            if decision:
                edges.append((u, v))

    graph = Graph(vertices, edges)
    for vertex in vertices:
        graph.set_vertex_color(vertex, colors[vertex])
    return graph


def gs_npk(n, p, k, q=0.5, colors=None, adversary=probabilistic_man):
    """
    semi random graph gen

    n: number vertices
    p: rate of edge reversal 0<=p<=1
    k: Number of color classes 0<k<n
    q: prob of include edge in graph 0<=q<=1 (default 0.5)
    colors: dict of vertex to color class (default None)
    adversary: function that takes q and returns True/False (default probabilistic_man)
    """
    # setup
    rng = random.Random()
    vertices = list(range(n))
    # partition into k color classes
    if colors is None:
        colors = {vertex: rng.randrange(k) for vertex in vertices}

    g = gen_graph(n, p, colors, adversary, q)

    return g


def gs_b_npk(n, p, k, q=0.5, colors=None, adversary=probabilistic_man):
    """
    Generate a balanced semi-random graph.

    n: number vertices
    p: rate of edge reversal 0<=p<=1
    k: Number of color classes 0<k<n
    q: prob of include edge in graph 0<=q<=1 (default 0.5)
    colors: dict of vertex to color class (default None)
    adversary: function that takes q and returns True/False (default probabilistic_man)
    """
    vertices = list(range(n))

    # class sizes for colors
    if colors is None:
        colors = {vertex: vertex % k for vertex in vertices}

    g = gen_graph(n, p, colors, adversary, q)
    return g
