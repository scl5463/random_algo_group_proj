import networkx as nx
from itertools import combinations

def link(graph, k, detailed_output=False, print_h=False):
    """
    Link algorithm for semi-random graphs

    Params:
    graph: instance of Graph interface (should have been instantiated with semi_random gs_npk)
    k: # of colors
    detailed_output: bool indicating whether or not output should be verbose
    print_h: bool indicating whether or not to display the inferred graph H

    Return Values:
    If success, dictionary mapping vertices to colors.
    Else, None if algorithm fails.
    """
    # get the provided graph as a networkx graph
    # for better/efficient processing of cliques
    G = graph.get_networkx_graph()
    vertices = graph.vertices

    # define t as k-1
    # endpoints of a (k-1)-link must be the same color
    t = k-1

    # define intermediary/inferred graph H
    # H stores same-color relationships inferred from G
    # same vertices as G, but edges represent same-color vertex pairs
    H = nx.Graph()
    H.add_nodes_from(vertices)

    # retrieve all neighbors of each vertex
    neighbors = {}
    for v in vertices:
        neighbors[v] = set(G.neighbors(v))
        # the word neighbor no longer looks real to me

    # now we can start dealing with t-cliques (clique with t vertices)

    # we'll need to remember which cliques we've seen
    seen_cliques = set()

    # each t-clique is contained within at least one maximal clique
    for maximal_clique in nx.find_cliques(G):  # find_cliques() finds only maximal cliques

        # start with simple fail condition
        if len(maximal_clique) < t:
            continue

        # enumerate all possible size t subsets of the clique
        # each vertex in a size t=k-1 clique should be a different color
        for clique_tuple in combinations(maximal_clique, t):
            # ensure that the tuple is immutable
            C = frozenset(clique_tuple)

            # don't process if we've already seen this clique
            if C in seen_cliques:
                continue
            # and mark this one as seen when we process it
            seen_cliques.add(C)

            # find vertices that are adjacent to *every* vertex in the clique
            # start with all the vertices in the graph
            # for each vertex in the clique:
            #   only keep vertices that are adjacent to (neighboring) that vertex
            #   (repeated intersections means we'll only end up with vertices adjacent to ALL in the clique)
            # these are "common neighbors" of the clique C
            common_neighbors = set(vertices)
            for v in C:
                common_neighbors.intersection_update(neighbors[v])

            # now, find each pair of common neighbors that are not adjacent
            # each of these pairs forms endpoints of a t-link
            for x,y in combinations(common_neighbors, 2):
                if not G.has_edge(x,y): # if x and y are unconnected in the original graph
                    H.add_edge(x,y)
                    if print_h:
                        print(f"\tAdding inferred edge ({x},{y})")


    # now, retrieve all connected components in the inferred graph
    # these should be all the x,y pairs which we've identified as same-color
    # along with their new neighbors!
    components = list(nx.connected_components(H))

    # if detailed output is turned on, print out all vertices in each connected component w/ colors identified
    if detailed_output:
        for component in nx.connected_components(H):
            vertices_in_component = list(component)

            # should always only be one original color class per identified component if alg. is working
            original_colors = {
                graph.get_vertex_color(v)
                for v in vertices_in_component
            }

            print(f"Component size: {len(component)}, Vertices: {vertices_in_component}, Original colors: {original_colors}")

    # we succeed only when exactly k pairs were identified
    # so fail otherwise
    if len(components) != k:
        return None

    # if we got here, algorithm was successful. close it out!
    # assign a color to each connected component
    # note color can just be an index, since actual specific colors are arbitrary
    coloring = {}
    for color, pair in enumerate(components):
        for vertex in pair:
            coloring[vertex] = color

    # validate the assigned coloring
    # (ensure that no adjacent vertices were assigned the same color)
    for u, v in G.edges():
        if coloring[u] == coloring[v]:
            return None

    # moved this to a separate helper function in link_demo for clarity
    # # now store the coloring in the original Graph
    # graph.clear_colors()
    # for vertex, color in coloring.items():
    #     graph.set_vertex_color(vertex, color)

    # if config print_h is True, display the inferred graph H
    # if print_h:
    #     nx.draw_networkx(
    #         H,
    #         pos=nx.spring_layout(H, seed=1),
    #         with_labels=True
    #     )

    # finally, return the coloring
    return coloring