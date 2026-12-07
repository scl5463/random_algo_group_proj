def yes_man(q=None):
    """
    An adversary that always answers "yes" to any query.
    """
    return True


def no_man(q=None):
    """
    An adversary that always answers "no" to any query.
    """
    return False


def probabilistic_man(q):
    """
    An adversary that answers "yes" with probability q and "no" with probability 1-q.
    """
    import random

    return random.random() < q
