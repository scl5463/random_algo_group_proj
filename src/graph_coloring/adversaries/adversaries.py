def yes_man(u=None, v=None, degrees=None, q=None):
    """
    An adversary that always answers "yes" to any query.
    """
    return True


def no_man(u=None, v=None, degrees=None, q=None):
    """
    An adversary that always answers "no" to any query.
    """
    return False


def probabilistic_man(q, u=None, v=None, degrees=None):
    """
    An adversary that answers "yes" with probability q and "no" with probability 1-q.
    """
    import random

    return random.random() < q


def majority_man(q, u, v, degrees):
    """
    adaptive adversary that answers "yes" if the average degree of the pair (u, v)
    is greater than the average degree of the graph,
    and "no" otherwise.
    If the average degrees are equal, it uses probabilistic_man to decide.
    """
    average_degree = sum(degrees.values()) / len(degrees)
    pair_degree = (degrees[u] + degrees[v]) / 2

    if pair_degree > average_degree:
        return True

    if pair_degree < average_degree:
        return False

    return probabilistic_man(q)
