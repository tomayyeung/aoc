import math


def intify(contents: list):
    """Turns contents into a list of ints in-place"""
    contents[:] = [int(x) for x in contents]


def dist(a, b):
    """Calculate Euclidean distance between two points `a` and `b`"""
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return math.sqrt(dx * dx + dy * dy)
