from graph_coloring.generators.random import random_graph
from tqdm import tqdm
import math

from decimal import Decimal

def find_pr_same_b_l(number_of_colors, l): 

    # The recursive formula in equation (5) of the paper. This finds the probability that two nodes of the same color have a simple path of length l between them.

    if l > 2: 
        return ((1 - 1 / number_of_colors) ** (l - 1)) - (1 / number_of_colors * (((1 - 1 / number_of_colors) ** (l - 2)) - (1 / number_of_colors * find_pr_same_b_l(number_of_colors, l - 2))))
    elif l == 2: 
        return 1 - 1 / number_of_colors 
    else:
        return 0 # nodes of the same color cannot be adjacent nodes, so the probability is 0.

def l_path(graph, number_of_nodes, number_of_colors):

    # The l-path algorithm as described in the paper.

    avg_degree = sum(len(neighbors) for neighbors in graph.adjacency_list.values()) / number_of_nodes

    # Estimating p.
    p_hat = avg_degree / (number_of_nodes * (1 - (1 / number_of_colors)))

    # Picking the smallest path length 'l' such that p_hat^l * number_of_nodes^(l-1) >= n^(1/3).
    # Note that I am using Decimal to avoid Overflows.
    l = 1 
    while ((Decimal(str(p_hat)) ** Decimal(l)) * (Decimal(number_of_nodes) ** Decimal(l - 1))) < (Decimal(number_of_nodes) ** Decimal(str(1 / 3))):
        l += 1

        # Timeout threshold. 
        if l > 1000: # This occurs if the speed at which p_hat^l falls is faster than the speed at which n^(l-1) grows.  
            print(f"Timeout: l exceeded 1000. Halting.")
            return None, None

    lambda_hat = 1 / (number_of_colors ** (l - 1))

    pr_same_b_l = find_pr_same_b_l(number_of_colors, l)

    n_minus_2_l_minus_1 = Decimal(1)
    for i in range(l - 1):
        n_minus_2_l_minus_1 *= Decimal(number_of_nodes - 2 - i)

    expected_number_of_paths = (Decimal(str(p_hat)) ** Decimal(l)) * Decimal(n_minus_2_l_minus_1) * Decimal(str(pr_same_b_l))

    # Note that n = 1 never reaches here because it will get timed out in the while loop above. So we can safely take log(n) here.
    K = expected_number_of_paths / Decimal(str(math.log(number_of_nodes)))

    # Running the coloring algorithm:

    path_range = [Decimal(1 - lambda_hat / 3) * expected_number_of_paths, Decimal(1 + lambda_hat / 3) * expected_number_of_paths]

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
                return None, K 
        
        # Checking if S_i is independent.
        if not graph.is_independent_set(S_i):
            return None, K

        # If both conditions are satisfied, coloring all nodes in S_i with the current color.
        for node in S_i:
            graph.set_vertex_color(node, color)

        # Removing the colored nodes from the uncolored set
        uncolored_nodes.difference_update(S_i)
        
    # Checking if each vertex has been colored. If not, halting.
    if not graph.is_colored():
        return None, K

    return graph, K

def run_single_experiment(args):

    # Helper method to run a single experiment with given parameters.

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

    # Using multiprocessing to run experiments in parallel.
    from concurrent.futures import ProcessPoolExecutor
    import os

    number_of_nodes_list = [1, 10, 100, 1000, 10000] # Note that 10000 may be slow depending on the machine.
    epsilon_list = [0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.99]

    number_of_colors = 3
    runs_per_combination = 10

    K_success_list = []
    K_failure_list = []

    # Preparing all experiments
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

    # Running experiments in parallel.
    number_of_workers = min(os.cpu_count(), 8)

    print(f"Using {number_of_workers} workers.")
    print(f"Total experiments: {len(tasks)}")

    results = []

    with ProcessPoolExecutor(max_workers = number_of_workers) as executor:

        for result in tqdm(
            executor.map(run_single_experiment, tasks),
            total=len(tasks)
        ):
            results.append(result)

    # Organizing results by number of nodes.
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

    # Generating plots. 
    import matplotlib.pyplot as plt 

    # Preparing data for plotting average K with error bars vs number of nodes.
    n_values = number_of_nodes_list
    avg_K_success = [sum(success) / len(success) if success else 0 for success in K_success_list]
    avg_K_failure = [sum(failure) / len(failure) if failure else 0 for failure in K_failure_list]
    std_dev_K_success = [math.sqrt(sum((x - avg) ** 2 for x in success) / len(success)) if success else 0 for success, avg in zip(K_success_list, avg_K_success)]
    std_dev_K_failure = [math.sqrt(sum((x - avg) ** 2 for x in failure) / len(failure)) if failure else 0 for failure, avg in zip(K_failure_list, avg_K_failure)]

    # Conversion to float.
    avg_K_success = [float(x) for x in avg_K_success]
    avg_K_failure = [float(x) for x in avg_K_failure]
    std_dev_K_success = [float(x) for x in std_dev_K_success]
    std_dev_K_failure = [float(x) for x in std_dev_K_failure]

    # The actual plotting. 
    plt.figure(figsize = (12, 6))
    plt.errorbar(n_values, avg_K_success, yerr = std_dev_K_success, label = 'Successful Runs', fmt = 'o-', color = 'g')
    plt.errorbar(n_values, avg_K_failure, yerr = std_dev_K_failure, label = 'Unsuccessful Runs', fmt = 'o-', color = 'r')
    plt.title('Average K vs Number of Nodes')
    plt.xscale('log')
    plt.xlabel('Number of Nodes')
    plt.ylabel('Average K')
    plt.legend()
    plt.grid()

    # Saving the plot as a PNG file.
    plt.savefig('average_K_vs_number_of_nodes.png', dpi = 300)

    plt.show()

    # Plotting n vs ratio of successful runs to total runs
    success_ratios = [
        len(success) / (len(success) + len(failure)) if (len(success) + len(failure)) > 0 else 0
        for success, failure in zip(K_success_list, K_failure_list)
    ]

    # Plotting the success ratios vs number of nodes.
    plt.figure(figsize = (12, 6))
    plt.plot(n_values, success_ratios, marker = 'o', linestyle = '-', color = 'b')
    plt.title('Success Ratio vs Number of Nodes')
    plt.xscale('log')
    plt.xlabel('Number of Nodes')
    plt.ylabel('Success Ratio')
    plt.grid()

    # Saving the plot as a PNG file.
    plt.savefig('success_ratio_vs_number_of_nodes.png', dpi = 300)

    plt.show()