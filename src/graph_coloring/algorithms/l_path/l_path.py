from graph_coloring.graph.graph import Graph
from graph_coloring.generators.random import random_graph
from tqdm import tqdm

def find_pr_same_b_l(number_of_colors, l): 

    # The recursive formula in equation (5) of the paper: 

    if l > 2: 
        return ((1 - 1 / number_of_colors) ** (l - 1)) - (1 / number_of_colors * (((1 - 1 / number_of_colors) ** (l - 2)) - 
                                                                                  (1 / number_of_colors * find_pr_same_b_l(number_of_colors, l - 2))))
    else: 
        return 1 - 1 / number_of_colors 

def l_path(graph, number_of_nodes, number_of_colors):

    print("\n ---- Some required statistics ---- \n")

    avg_degree = sum(len(neighbors) for neighbors in graph.adjacency_list.values()) / number_of_nodes
    print(f"Average degree of the graph: {avg_degree}")

    p_hat = avg_degree / (number_of_nodes * (1 - (1 / number_of_colors)))
    print(f"Estimated probability of an edge (p_hat): {p_hat}")

    # Picking the smallest path length 'l' with even parity such that p_hat^l * number_of_nodes^(l-1) >= n^(1/3).
    l = 0 
    while (p_hat ** l) * (number_of_nodes ** (l - 1)) < (number_of_nodes ** (1 / 3)):
        l += 2
    print(f"Chosen path length (l): {l}")

    lambda_hat = 1 / (number_of_colors ** (l - 1))
    print(f"Estimated lambda (λ_hat): {lambda_hat}")

    pr_same_b_l = find_pr_same_b_l(number_of_colors, l)
    print(f"Probability that nodes of the same color have a simple path of length {l} with each consecutive pair having different colors (P_r^(same)[B_l]): {pr_same_b_l}")

    n_minus_2_l_minus_1 = 1
    for i in range(l - 1):
        n_minus_2_l_minus_1 *= (number_of_nodes - 2 - i)
    print(f"(n-2)_(l-1) i.e. (n-2) * (n-3) * ... * (n-l): {n_minus_2_l_minus_1}")

    expected_number_of_paths = (p_hat ** l) * n_minus_2_l_minus_1 * pr_same_b_l 
    print(f"Expected number of paths of length {l} between nodes of the same color (E): {expected_number_of_paths}")

    # Running the coloring algorithm:

    path_range = [(1 - lambda_hat / 3) * expected_number_of_paths, (1 + lambda_hat / 3) * expected_number_of_paths]
    print(f"Acceptable path range: {path_range}")

    print("\n ---- Running the coloring algorithm ---- \n")
    uncolored_nodes = set(range(number_of_nodes))
    for color in tqdm(range(number_of_colors)):

        # Picking any uncolored node
        if not uncolored_nodes:
            break

        node = uncolored_nodes.pop() 

        # Creating S_i which is the set containing the chosen uncolored node 'x' and all nodes with a number of simple paths of length l to x in the range given by 'path_range'.
        S_i = [node]

        path_counts = graph.count_simple_paths_from(node, l)

        for other_node in range(number_of_nodes):

            if other_node == node:
                continue

            path_count = path_counts.get(other_node, 0)

            if path_range[0] <= path_count <= path_range[1]:
                S_i.append(other_node)

        # Checking if S_i contains previously colored nodes.
        for node in S_i:
            if graph.get_vertex_color(node) is not None:
                # halting.
                print(f"\nNode {node} in S_i is already colored. Halting.\n")
                return
        
        # Checking if S_i is independent.
        if not graph.is_independent_set(S_i):
            print(f"\nS_i for color {color} is not independent. Halting.\n")
            return

        # If both conditions are satisfied, coloring all nodes in S_i with the current color.
        for node in S_i:
            graph.set_vertex_color(node, color)

        # Removing the colored nodes from the uncolored set
        uncolored_nodes.difference_update(S_i)
        
    # Checking if each vertex has been colored. If not, halting.
    if not graph.is_colored():
        print("\nNot all vertices have been colored. Halting.\n")
        return
    
    return graph

number_of_nodes = 20000 # This algorithm seems to require big values of 'n' to work well. 
probability_of_edge = 0.3
number_of_colors = 3 

print(f"Generating a random graph with {number_of_nodes} nodes, edge probability {probability_of_edge}, and {number_of_colors} colors. Once the graph is generated, we will erase color information and run the algorithm.")

new_graph = random_graph.randomg_npk(number_of_nodes, probability_of_edge, number_of_colors) 

# We erase the color information.
new_graph.clear_colors()

output_graph = l_path(new_graph, number_of_nodes, number_of_colors)

if output_graph is not None:
    print("\nThe algorithm completed successfully. The graph has been colored. We got lucky!\n")

    # Commenting this out because the graphs are huge.
    # output_graph.drawGraph()
else:
    print("\nThe algorithm was not successful. You may try again with a different random graph (just re-run the code). Note that the algorithm is not guaranteed to always work and seems to do better for large number of nodes.\n")