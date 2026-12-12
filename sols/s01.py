from sols import intify


def solve_p1(contents):
    intify(contents)

    counts = {}

    for i in contents:
        if i in counts:
            counts[i] += 1
        else:
            counts[i] = 1

    output = 1

    for _ in range(3):
        max_id, max_count = 0, 0
        for id, count in counts.items():
            if count > max_count:
                max_id, max_count = id, count

        output *= max_id
        del counts[max_id]

    return output


def solve_p2(contents):
    intify(contents)

    counts = {}

    for i in contents:
        if i in counts:
            counts[i] += 1
        else:
            counts[i] = 1

    output = 1

    for _ in range(3):
        min_id, min_count = 0, float("inf")
        for id, count in counts.items():
            if count < min_count:
                min_id, min_count = id, count

        output *= min_id
        del counts[min_id]

    return output
