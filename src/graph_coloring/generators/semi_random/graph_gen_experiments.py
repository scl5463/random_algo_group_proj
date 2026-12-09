from collections import Counter
from graph_coloring.generators.semi_random.semi_random_graph import gs_npk, gs_b_npk
import matplotlib.pyplot as plt
from statistics import mean, pstdev
from graph_coloring.adversaries.adversaries import probabilistic_man, majority_man


def plot_experiment_1(results, title):
    q_values = sorted({r["q"] for r in results})
    markers = ["o", "s", "^", "D", "x"]

    plt.figure(figsize=(10, 6))

    for q, marker in zip(q_values, markers):
        data = [r for r in results if r["q"] == q]

        p_values = [r["p"] for r in data]
        observed = [r["observed"] for r in data]
        expected = [r["expected"] for r in data]

        (line,) = plt.plot(p_values, expected, linestyle="--", label=f"q = {q}")

        plt.scatter(p_values, observed, marker=marker, color=line.get_color())

    plt.xlabel("Noise Rate (p)")
    plt.ylabel("Cross-Class Edge Density")
    plt.title(title)
    plt.ylim(-0.02, 1.02)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


def plot_experiment_2(results):
    partitions = [r["partition"] for r in results]
    cross_density = [r["cross_density"] for r in results]
    overall_density = [r["overall_density"] for r in results]

    x = range(len(partitions))
    width = 0.35

    plt.figure(figsize=(10, 6))

    plt.bar(
        [i - width / 2 for i in x], cross_density, width, label="Cross-Class Density"
    )

    plt.bar(
        [i + width / 2 for i in x],
        overall_density,
        width,
        label="Overall Density",
        hatch="//",
    )

    plt.xticks(x, partitions)
    plt.ylabel("Edge Density")
    plt.xlabel("Color Partition")
    plt.title("Effect of Color Partitioning on Graph Density")
    plt.legend()
    plt.tight_layout()
    plt.show()


def print_experiment_3(results):
    metrics = [
        "adaptive_density",
        "random_density",
        "adaptive_mean",
        "random_mean",
        "adaptive_std",
        "random_std",
    ]

    for metric in metrics:
        print(f"{metric}: {mean(r[metric] for r in results):.4f}")


def plot_experiment_3(results):
    adaptive_degrees = []
    random_degrees = []

    for result in results:
        adaptive_degrees.extend(result["adaptive_degrees"])
        random_degrees.extend(result["random_degrees"])

    bins = range(0, 211, 10)

    plt.hist(
        random_degrees,
        bins=bins,
        histtype="step",
        linestyle="--",
        linewidth=2,
        label="Probabilistic Adversary",
    )

    plt.hist(
        adaptive_degrees,
        bins=bins,
        histtype="step",
        linestyle="-",
        linewidth=2,
        label="Adaptive Adversary",
    )

    plt.xlabel("Vertex Degree")
    plt.ylabel("Frequency")
    plt.title("Effect of Adaptive Adversary on Vertex Degrees")
    plt.legend()
    plt.show()


def experiment_1(generator):
    """varying p and q, measure density of edges in the generated graph"""
    n = 300
    k = 3
    trials = 10

    p_values = [0, 0.1, 0.2, 0.3, 0.4, 0.5]
    q_values = [0, 0.25, 0.5, 0.75, 1]

    results = []

    for p in p_values:
        for q in q_values:
            densities = []

            for _ in range(trials):
                g = generator(n, p, k, q=q)

                # Determine color class sizes
                sizes = Counter(g.vertex_colors.values())

                # Calculate possible cross-class edges
                possible_edges = (n**2 - sum(s**2 for s in sizes.values())) // 2

                density = len(g.edges) / possible_edges
                densities.append(density)

            average_density = sum(densities) / trials
            expected_density = q + p - 2 * p * q

            results.append(
                {
                    "p": p,
                    "q": q,
                    "observed": average_density,
                    "expected": expected_density,
                }
            )

    return results


def experiment_2():
    """Measure the effect of color partitions on graph structure."""
    n = 300
    k = 3
    p = 0.1
    q = 0.25
    trials = 10

    partitions = {
        "Random": None,
        "Balanced": [100, 100, 100],
        "Moderate": [150, 100, 50],
        "Highly Unbalanced": [280, 10, 10],
    }

    results = []

    for name, sizes in partitions.items():
        colors = None

        # Construct the predefined color partition
        if sizes is not None:
            colors = {}
            vertex = 0

            for color, size in enumerate(sizes):
                for _ in range(size):
                    colors[vertex] = color
                    vertex += 1

        edge_counts = []
        cross_densities = []
        overall_densities = []
        average_degrees = []

        for _ in range(trials):
            g = gs_npk(n, p, k, q=q, colors=colors)

            class_sizes = Counter(g.vertex_colors.values())

            possible_edges = (n**2 - sum(s**2 for s in class_sizes.values())) // 2

            edge_counts.append(len(g.edges))
            cross_densities.append(len(g.edges) / possible_edges)
            overall_densities.append(len(g.edges) / (n * (n - 1) / 2))
            average_degrees.append(2 * len(g.edges) / n)

        results.append(
            {
                "partition": name,
                "edges": sum(edge_counts) / trials,
                "cross_density": sum(cross_densities) / trials,
                "overall_density": sum(overall_densities) / trials,
                "average_degree": sum(average_degrees) / trials,
            }
        )

    return results


def get_degrees(graph):
    degrees = {vertex: 0 for vertex in graph.vertices}

    for u, v in graph.edges:
        degrees[u] += 1
        degrees[v] += 1

    return list(degrees.values())


def experiment_3():
    n = 300
    k = 3
    p = 0.1
    trials = 10

    possible_edges = 30000

    results = []

    for _ in range(trials):

        adaptive_graph = gs_b_npk(n, p, k, q=0.25, adversary=majority_man)

        adaptive_density = len(adaptive_graph.edges) / possible_edges

        # Calculate q to match the adaptive graph's density
        q = (adaptive_density - p) / (1 - 2 * p)
        q = max(0, min(1, q))

        random_graph = gs_b_npk(n, p, k, q=q, adversary=probabilistic_man)

        adaptive_degrees = get_degrees(adaptive_graph)
        random_degrees = get_degrees(random_graph)

        results.append(
            {
                "adaptive_density": adaptive_density,
                "random_density": len(random_graph.edges) / possible_edges,
                "adaptive_mean": mean(adaptive_degrees),
                "random_mean": mean(random_degrees),
                "adaptive_std": pstdev(adaptive_degrees),
                "random_std": pstdev(random_degrees),
                "adaptive_degrees": adaptive_degrees,
                "random_degrees": random_degrees,
            }
        )

    return results


if __name__ == "__main__":
    general_results = experiment_1(gs_npk)
    plot_experiment_1(general_results, "General Results")
    general_results_balanced = experiment_1(gs_b_npk)
    plot_experiment_1(general_results_balanced, "Balanced Results")
    partition_results = experiment_2()
    plot_experiment_2(partition_results)
    experiment_3_results = experiment_3()
    print_experiment_3(experiment_3_results)
    plot_experiment_3(experiment_3_results)
