def solve_p1(contents):
    seed: str = contents[0].split(" ")[1]
    pw_start = int(contents[1].split(" ")[2])
    pw_len = int(contents[2].split(" ")[2])

    n = 1
    while len(seed) < pw_start + pw_len:
        start = n + n - 2
        end = n - 2
        letters = seed[0] if n == 1 else seed[start:end:-1]
        seed += letters
        n += 1

    return seed[pw_start - 1 : pw_start + pw_len - 1]
