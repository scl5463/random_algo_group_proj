import random
import math
from graph_coloring.adversaries.adversaries import probabilistic_man, yes_man
from graph_coloring.graph.graph import Graph


def gen_graph(n, p, colors, adversary, q):
    rng = random.Random()
    vertices = list(range(n))
    edges = []
    degrees = {vertex: 0 for vertex in vertices}
    pairs = []

    for u in range(n):
        for v in range(u + 1, n):
            if colors[u] != colors[v]:
                pairs.append((u, v))
    rng.shuffle(pairs)
    # so that earlier pairs don't get an advantage in the adversary's decision

    for u, v in pairs:
        decision = adversary(q, u, v, degrees)
        if rng.random() < p:
            decision = not decision
        if decision:
            edges.append((u, v))
            degrees[u] += 1
            degrees[v] += 1

    graph = Graph(vertices, edges)
    for vertex in vertices:
        graph.set_vertex_color(vertex, colors[vertex])
    return graph


def gsb_npk(n, p, k, C, q=0.5):
    """
    balanced semi random graph gen (GSB model)

    n: number vertices
    p: rate of edge reversal
    k: number of color classes
    C: tuple of k constant fractions; class i gets at least ceil(C[i] * n) vertices
    q: prob of include edge in graph (default 0.5)
    """
    # validate C
    if len(C) != k:
        raise ValueError(f"len(C) = {len(C)} must equal k = {k}")
    if any(c <= 0 for c in C):
        raise ValueError("every fraction in C must be > 0")
    if sum(C) > 1 + 1e-9:
        raise ValueError(f"fractions in C sum to {sum(C)}, must be <= 1")

    # setup
    rng = random.Random()
    vertices = list(range(n))
    edges = []

    # minimum size of each class
    # (epsilon guards float error: 0.1 * 30 = 3.0000000000000004 -> ceil would give 4)
    sizes = [math.ceil(c * n - 1e-9) for c in C]
    if sum(sizes) > n:
        raise ValueError(
            f"n = {n} too small to give every class its minimum size {sizes}"
        )

    # hand out leftover vertices round robin
    leftover = n - sum(sizes)
    for i in range(leftover):
        sizes[i % k] += 1

    # partition shuffled vertices into k color classes of the chosen sizes
    order = vertices[:]
    rng.shuffle(order)
    colors = {}
    start = 0
    for color, size in enumerate(sizes):
        for vertex in order[start : start + size]:
            colors[vertex] = color
        start += size

    # for each pair of vertices ( in different color classes ), adversary decide if pair gets
    # an edge in graph and then chooses to reverse it with
    # probability p
    for u in range(n):
        for v in range(u + 1, n):
            if colors[u] == colors[v]:
                continue
            probabilistic_decision = probabilistic_man(q)
            if rng.random() < p:
                probabilistic_decision = not probabilistic_decision
            if probabilistic_decision:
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
