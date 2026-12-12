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
