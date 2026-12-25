def solve_p1(contents):
    assert len(contents) == 1, "expected one line of program"

    program = contents[0]

    colors = "roygbv"
    pos = {}
    for i, c in enumerate(colors):
        pos[c] = i

    curr = colors[0]
    output = 0
    for c in program:
        if c == curr:
            output += len(colors)
        else:
            output += (pos[c] - pos[curr]) % len(colors)
            curr = c

    return output


def solve_p2(contents: list[str]):
    # greedy: place all r's, then all v's, etc
    assert len(contents) == 1, "expected one line of program"

    program = contents[0]
    colors = "oygbvr"
    curr_idx = len(colors) - 1

    output = 0
    for i, c in reversed(list(enumerate(colors))):
        # print(c)
        # r -> r = 6, while r -> o = 1, r -> y = 2, etc.
        cnt = program.count(c)
        # print(cnt)

        if cnt > 0:
            output -= curr_idx - i
            curr_idx = i

        output += len(colors) * cnt
        # print(output)

    return output
