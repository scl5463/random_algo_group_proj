from graph_coloring.graph.graph import Graph
from graph_coloring.generators.random import random_graph
from tqdm import tqdm
import math

from decimal import Decimal

def find_pr_same_b_l(number_of_colors, l): 

    # The recursive formula in equation (5) of the paper: 

    if l > 2: 
        return ((1 - 1 / number_of_colors) ** (l - 1)) - (1 / number_of_colors * (((1 - 1 / number_of_colors) ** (l - 2)) - 
                                                                                  (1 / number_of_colors * find_pr_same_b_l(number_of_colors, l - 2))))
    elif l == 2: 
        return 1 - 1 / number_of_colors 
    else:
        return 0 # node of the same color cannot be adjacent nodes, so the probability is 0.

def l_path(graph, number_of_nodes, number_of_colors):

    #print("\n ---- Some required statistics ---- \n")

    avg_degree = sum(len(neighbors) for neighbors in graph.adjacency_list.values()) / number_of_nodes
    #print(f"Average degree of the graph: {avg_degree}")

    p_hat = avg_degree / (number_of_nodes * (1 - (1 / number_of_colors)))
    #print(f"Estimated probability of an edge (p_hat): {p_hat}")

    if(p_hat == 0):
        return None, None

    # Picking the smallest path length 'l' such that p_hat^l * number_of_nodes^(l-1) >= n^(1/3).
    l = 1 
    #print((Decimal(number_of_nodes) ** Decimal(str(1 / 3))))
    while ((Decimal(str(p_hat)) ** Decimal(l)) * (Decimal(number_of_nodes) ** Decimal(l - 1))) < (Decimal(number_of_nodes) ** Decimal(str(1 / 3))):
        """print((Decimal(str(p_hat)) ** Decimal(l)))
        print((Decimal(number_of_nodes) ** Decimal(l - 1)))"""
        l += 1

        # timeout break
        if l > 1000: # This is essentially because the speed at which p_hat^l falls is faster than the speed at which n^(l-1) grows.  
            print(f"Timeout: l exceeded 1000. Halting.")
            return None, None

    #print(f"Chosen path length (l): {l}")

    lambda_hat = 1 / (number_of_colors ** (l - 1))
    #print(f"Estimated lambda (λ_hat): {lambda_hat}")

    pr_same_b_l = find_pr_same_b_l(number_of_colors, l)
    #print(f"Probability that nodes of the same color have a simple path of length {l} with each consecutive pair having different colors (P_r^(same)[B_l]): {pr_same_b_l}")

    n_minus_2_l_minus_1 = Decimal(1)
    for i in range(l - 1):
        n_minus_2_l_minus_1 *= Decimal(number_of_nodes - 2 - i)
    #print(f"(n-2)_(l-1) i.e. (n-2) * (n-3) * ... * (n-l): {n_minus_2_l_minus_1}")

    expected_number_of_paths = (Decimal(str(p_hat)) ** Decimal(l)) * Decimal(n_minus_2_l_minus_1) * Decimal(str(pr_same_b_l))

    K = expected_number_of_paths / Decimal(number_of_nodes ** (1 / 3))
    #print(f"K = E / n^(1/3): {K}")

    # Running the coloring algorithm:

    path_range = [Decimal(1 - lambda_hat / 3) * expected_number_of_paths, Decimal(1 + lambda_hat / 3) * expected_number_of_paths]
    #print(f"Acceptable path range: {path_range}")

    #print("\n ---- Running the coloring algorithm ---- \n")
    uncolored_nodes = set(range(number_of_nodes))
    for color in range(number_of_colors):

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
                #print(f"\nNode {node} in S_i is already colored. Halting.\n")
                return None, K 
        
        # Checking if S_i is independent.
        if not graph.is_independent_set(S_i):
            #print(f"\nS_i for color {color} is not independent. Halting.\n")
            return None, K

        # If both conditions are satisfied, coloring all nodes in S_i with the current color.
        for node in S_i:
            graph.set_vertex_color(node, color)

        # Removing the colored nodes from the uncolored set
        uncolored_nodes.difference_update(S_i)
        
    # Checking if each vertex has been colored. If not, halting.
    if not graph.is_colored():
        #print("\nNot all vertices have been colored. Halting.\n")
        return None, K

    return graph, K

def run_single_experiment(args):
    number_of_nodes, epsilon, offset, number_of_colors, seed = args

    import random
    random.seed(seed)

    probability_of_edge = number_of_nodes**(-1 + epsilon) + offset

    new_graph = random_graph.randomg_npk(
        number_of_nodes,
        probability_of_edge,
        number_of_colors
    )

    new_graph.clear_colors()

    output_graph, K = l_path(
        new_graph,
        number_of_nodes,
        number_of_colors
    )

    if output_graph is not None:
        return "success", K

    elif K is not None:
        return "failure", K

    return "skipped", None


if __name__ == "__main__":

    from concurrent.futures import ProcessPoolExecutor
    import os

    number_of_nodes_list = [1, 10, 100, 1000]#, 10000]
    epsilon_list = [0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.99]

    number_of_colors = 3
    runs_per_combination = 10

    K_success_list = []
    K_failure_list = []

    # Prepare all experiments
    tasks = []
    seed = 42

    for number_of_nodes in number_of_nodes_list:

        for epsilon in epsilon_list:

            offset_upper_bound = 1 - number_of_nodes**(-1 + epsilon)

            offsets = [
                offset_upper_bound * i / 5
                for i in range(5)
            ]

            for offset in offsets:

                for run in range(runs_per_combination):

                    tasks.append((
                        number_of_nodes,
                        epsilon,
                        offset,
                        number_of_colors,
                        seed
                    ))

                    seed += 1

    # Run experiments in parallel
    number_of_workers = os.cpu_count()

    print(f"Using {number_of_workers} workers.")
    print(f"Total experiments: {len(tasks)}")

    results = []

    with ProcessPoolExecutor(max_workers=number_of_workers) as executor:

        for result in tqdm(
            executor.map(run_single_experiment, tasks),
            total=len(tasks)
        ):
            results.append(result)

    # Organize results by number of nodes
    for number_of_nodes in number_of_nodes_list:

        K_success_node = []
        K_failure_node = []

        for task, result in zip(tasks, results):

            if task[0] != number_of_nodes:
                continue

            status, K = result

            if status == "success":
                K_success_node.append(K)

            elif status == "failure":
                K_failure_node.append(K)

        K_success_list.append(K_success_node)
        K_failure_list.append(K_failure_node)

    # Plot n vs average K (with error bars) with different colors for successful and unsuccessful runs.
    import matplotlib.pyplot as plt 

    # Prepare data for plotting
    n_values = number_of_nodes_list
    avg_K_success = [sum(success) / len(success) if success else 0 for success in K_success_list]
    avg_K_failure = [sum(failure) / len(failure) if failure else 0 for failure in K_failure_list]
    std_dev_K_success = [math.sqrt(sum((x - avg) ** 2 for x in success) / len(success)) if success else 0 for success, avg in zip(K_success_list, avg_K_success)]
    std_dev_K_failure = [math.sqrt(sum((x - avg) ** 2 for x in failure) / len(failure)) if failure else 0 for failure, avg in zip(K_failure_list, avg_K_failure)]

    # conversion to float
    avg_K_success = [float(x) for x in avg_K_success]
    avg_K_failure = [float(x) for x in avg_K_failure]
    std_dev_K_success = [float(x) for x in std_dev_K_success]
    std_dev_K_failure = [float(x) for x in std_dev_K_failure]

    # Create the plot
    plt.figure(figsize=(12, 6))
    plt.errorbar(n_values, avg_K_success, yerr=std_dev_K_success, label='Successful Runs', fmt='o-', color='g')
    plt.errorbar(n_values, avg_K_failure, yerr=std_dev_K_failure, label='Unsuccessful Runs', fmt='o-', color='r')
    plt.title('Average K vs Number of Nodes')
    plt.xscale('log')
    plt.xlabel('Number of Nodes')
    plt.ylabel('Average K')
    plt.legend()
    plt.grid()
    plt.show()

    # plot n vs ratio of successful runs to total runs
    success_ratios = [
        len(success) / (len(success) + len(failure)) if (len(success) + len(failure)) > 0 else 0
        for success, failure in zip(K_success_list, K_failure_list)
    ]

    # Plot the success ratios
    plt.figure(figsize=(12, 6))
    plt.plot(n_values, success_ratios, marker='o', linestyle='-', color='b')
    plt.title('Success Ratio vs Number of Nodes')
    plt.xscale('log')
    plt.xlabel('Number of Nodes')
    plt.ylabel('Success Ratio')
    plt.grid()
    plt.show()

"""if __name__ == "__main__":
    number_of_nodes_list = [1, 10, 100, 1000, 10000]
    epsilon_list = [0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.99]
    offset_list = [0.1, 0.2, 0.3, 0.4, 0.5] 
    number_of_colors = 3

K_success_list = [] # to store the successful K values for each run.
K_failure_list = [] # to store the unsuccessful K values for each run.

import random
random.seed(42) # setting a seed for reproducibility.

for number_of_nodes in number_of_nodes_list:
    K_success_node = []
    K_failure_node = []
    for epsilon in epsilon_list: 

        probability_of_edge = number_of_nodes**(-1 + epsilon) 

        offset_upper_bound = 1 - number_of_nodes**(-1 + epsilon)
        # getting 5 evenly spaced values between 0 and offset_upper_bound
        offset_list = [offset_upper_bound * i / 5 for i in range(5)]

        for offset in offset_list:
            print(f"\nRunning the algorithm for number_of_nodes={number_of_nodes}, epsilon={epsilon}, offset={offset}, number_of_colors={number_of_colors}...\n")
            for runs in range(10): # running the algorithm 10 times for each combination of parameters.
                probability_of_edge = number_of_nodes**(-1 + epsilon) + offset # adding offset.

                #print(f"Generating a random graph with {number_of_nodes} nodes, edge probability {probability_of_edge}, and {number_of_colors} colors. Once the graph is generated, we will erase color information and run the algorithm.")

                new_graph = random_graph.randomg_npk(number_of_nodes, probability_of_edge, number_of_colors) 

                # We erase the color information.
                new_graph.clear_colors()

                output_graph, K = l_path(new_graph, number_of_nodes, number_of_colors) 

                if output_graph is not None:
                    #print(K)
                    K_success_node.append(K)

                    #print("\nThe algorithm completed successfully. The graph has been colored. We got lucky!\n")

                    # Commenting this out because the graphs are huge.
                    # output_graph.drawGraph()
                else:
                    if K is not None:
                        K_failure_node.append(K)

                    #print("\nThe algorithm was not successful. You may try again with a different random graph (just re-run the code). Note that the algorithm is not guaranteed to always work and seems to do better for large number of nodes.\n")

    K_success_list.append(K_success_node)
    K_failure_list.append(K_failure_node)


# Plot n vs average K (with error bars) with different colors for successful and unsuccessful runs.
import matplotlib.pyplot as plt 

# Prepare data for plotting
n_values = number_of_nodes_list
avg_K_success = [sum(success) / len(success) if success else 0 for success in K_success_list]
avg_K_failure = [sum(failure) / len(failure) if failure else 0 for failure in K_failure_list]
std_dev_K_success = [math.sqrt(sum((x - avg) ** 2 for x in success) / len(success)) if success else 0 for success, avg in zip(K_success_list, avg_K_success)]
std_dev_K_failure = [math.sqrt(sum((x - avg) ** 2 for x in failure) / len(failure)) if failure else 0 for failure, avg in zip(K_failure_list, avg_K_failure)]

# conversion to float
avg_K_success = [float(x) for x in avg_K_success]
avg_K_failure = [float(x) for x in avg_K_failure]
std_dev_K_success = [float(x) for x in std_dev_K_success]
std_dev_K_failure = [float(x) for x in std_dev_K_failure]

# Create the plot
plt.figure(figsize=(12, 6))
plt.errorbar(n_values, avg_K_success, yerr=std_dev_K_success, label='Successful Runs', fmt='o-', color='g')
plt.errorbar(n_values, avg_K_failure, yerr=std_dev_K_failure, label='Unsuccessful Runs', fmt='o-', color='r')
plt.title('Average K vs Number of Nodes')
plt.xscale('log')
plt.xlabel('Number of Nodes')
plt.ylabel('Average K')
plt.legend()
plt.grid()
plt.show()"""