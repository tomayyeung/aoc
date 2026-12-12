def intify(contents: list):
    """Turns contents into a list of ints in-place"""
    contents[:] = [int(x) for x in contents]
