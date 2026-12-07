from itertools import permutations

from graph_coloring.generators.semi_random.semi_random_graph import gs_npk
from graph_coloring.algorithms.link.link import link

# quick little tester for Link

n = 100
k = 3
p = 0.1


# Got the accuracy function from ChatGPT, full disclaimer
def coloring_accuracy(graph, coloring, k):
    if coloring is None:
        return 0.0

    best_accuracy = 0

    for perm in permutations(range(k)):
        correct = 0

        for vertex in graph.vertices:
            actual = graph.get_vertex_color(vertex)
            predicted = coloring[vertex]

            if perm[predicted] == actual:
                correct += 1

        best_accuracy = max(best_accuracy, correct)

    return best_accuracy / len(graph.vertices)



def main():
    graph = gs_npk(n,p,k)
    coloring = link(graph, k)

    if coloring is None:
        print("Link failed :(")
    else:
        print("Link succeeded :D")
        accuracy = coloring_accuracy(graph, coloring, k)
        print(f"Coloring Recovery Accuracy: {accuracy:.4%}")
        graph.drawGraph()



if __name__ == "__main__":
    main()