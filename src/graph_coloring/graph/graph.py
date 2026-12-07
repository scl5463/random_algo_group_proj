import networkx as nx
import gcol
import matplotlib.pyplot as plt

# graph class for uniformity in
# graph coloring algorithms and
# random graph creation algos
# will have edges, vertices, and adjacency list, and vertices colors
# add functions here as you work on algos


# class for graph representation
class Graph:
    # creates graph
    # param vertices: list of int
    # param edges: list of tuples (u, v)
    def __init__(self, vertices, edges):
        self.vertices = vertices  # list of int or str
        self.edges = edges  # list of tuples (u, v)
        self.adjacency_list = self.create_adjacency_list()
        self.vertex_colors = {vertex: None for vertex in vertices}

    def create_adjacency_list(self):
        # outputs a dict where keys are vertices and
        # values are lists of adjacent vertices
        adjacency_list = {vertex: [] for vertex in self.vertices}
        for edge in self.edges:
            u, v = edge
            adjacency_list[u].append(v)
            adjacency_list[v].append(u)  # Assuming undirected graph
        return adjacency_list

    def clear_colors(self):
        self.vertex_colors = {vertex: None for vertex in self.vertices}

    # gives a vertex a color
    # param vertex: int vertex number
    # param color: int color index
    def set_vertex_color(self, vertex, color):
        if vertex in self.vertex_colors:
            self.vertex_colors[vertex] = color

    def get_vertex_color(self, vertex):
        return self.vertex_colors.get(vertex)

    def is_colored(self):
        return all(color is not None for color in self.vertex_colors.values())
    
    def valid_coloring(self, k:int) -> bool:
        """
        Check that the graph has a valid coloring of k colors
        """

       # every vertex must be colored
        if not self.is_colored():
            return False

        # at most k distinct colors
        if len(set(self.vertex_colors.values())) > k:
            return False

        # no edge has both endpoints the same color
        if any(self.get_vertex_color(u) == self.get_vertex_color(v) for u, v in self.edges): 
            return False
        return True

    def get_neighbors(self, vertex):
        return self.adjacency_list.get(vertex, [])

    def get_neighbors_subset(self,vertex_set):
        """
        Neighborhood N(S) of a set of vertices S: the union of the
        neighborhoods of every vertex in S (open neighborhood, as in
        Blum & Spencer, Section 2).

        Args:
            vertex_set (iterable): vertices S
        Returns:
            set: all vertices adjacent to at least one vertex in S
        """
        neighbors = set()
        for v in vertex_set:
            neighbors.update(self.get_neighbors(v))
        return neighbors

    def is_independent(self, vertex_set) -> bool:
        """
        Check whether a set of vertices is independent: no two vertices
        in the set are adjacent.

        Args:
            vertex_set (iterable): vertices to check
        Returns:
            bool: True if no edge has both endpoints in vertex_set
        """
        vertex_set = set(vertex_set)
        return not any(u in vertex_set and v in vertex_set for u, v in self.edges)
    
    # check if a set of vertices is independent (no two vertices are adjacent)
    def is_independent_set(self, vertices):
        vertex_set = set(vertices)

        for vertex in vertex_set:
            for neighbor in self.adjacency_list[vertex]:
                if neighbor in vertex_set:
                    return False

        return True

    # counts the number of simple paths of a given length starting from a specific vertex
    def count_simple_paths_from(self, start_vertex, length):
        path_counts = {}

        visited = {start_vertex}

        def dfs(current_vertex, remaining_length):

            if remaining_length == 0:
                path_counts[current_vertex] = (
                    path_counts.get(current_vertex, 0) + 1
                )
                return

            for neighbor in self.adjacency_list[current_vertex]:

                if neighbor not in visited:
                    visited.add(neighbor)

                    dfs(neighbor, remaining_length - 1)

                    visited.remove(neighbor)

        dfs(start_vertex, length)

        return path_counts

    # gets the graph in networkx format
    def get_networkx_graph(self):
        G = nx.Graph()
        G.add_nodes_from(self.vertices)
        G.add_edges_from(self.edges)
        return G

    # draws the graph on matplotlib with colors
    def drawGraph(self):
        G = self.get_networkx_graph()
        nx.draw_networkx(
            G,
            pos=nx.spring_layout(G, seed=1),
            node_color=gcol.get_node_colors(G, self.vertex_colors),
        )
        plt.show()

    def two_coloring(self, vertex_subset=None) -> bool:
        """
        Check if a 2-coloring exists, using DFS. With vertex_subset given,
        checks the induced subgraph G|vertex_subset instead: only vertices
        in the subset are colored, and edges leaving the subset are ignored.

        All colors are cleared first. On success, vertices in the subset
        (or all vertices) are colored 0/1 in place; on failure, colors are
        cleared again.

        Args:
            vertex_subset (iterable, optional): vertices to 2-color.
                Defaults to all vertices.
        Returns:
            bool: True if a 2-coloring was found, False otherwise
        """
        # default to the whole graph; use a set for O(1) membership checks
        if vertex_subset is None:
            vertex_subset = self.vertices
        subset = set(vertex_subset)

        # Ensure graph is not colored
        self.clear_colors()

        frontier = []
        for v in subset:

            # check if vertex v is uncolored
            if self.get_vertex_color(v) is None:
                self.set_vertex_color(v, 0)
                frontier.append(v)

                # while frontier is not empty
                while frontier:
                    u = frontier.pop()
                    u_color = self.get_vertex_color(u)
                    for w in self.get_neighbors(u):

                        # ignore edges that leave the subset
                        if w not in subset:
                            continue

                        # check if vertex w is uncolored
                        w_color = self.get_vertex_color(w)
                        if w_color is None:
                            self.set_vertex_color(w, u_color ^ 1)
                            frontier.append(w)

                        # check for conflicting color assignment
                        # if so clear colors and return false
                        elif w_color == u_color:
                            self.clear_colors()
                            return False
                        
        # two coloring was successful
        return True
