import itertools


def solve_p1(contents):
    print(contents)

    def test(instructions: str, barcode: str) -> bool:
        """returns true if given instructions can generate the barcode, false otherwise"""

        for i, c in enumerate(barcode):
            inst = instructions[i % len(instructions)]
            if inst != c and c != "?":
                return False

        return True

    def find(barcode):
        """test every possible instruction against the barcode for every length from 1 up to barcode length"""
        for length in range(1, len(barcode) + 1):
            for instructions in itertools.product(colors, repeat=length):
                if test("".join(instructions), barcode):
                    return length

        # unreachable
        return 0

    colors = "roygbv"

    output = 0

    for barcode in contents:
        output += find(barcode)

    return output


def solve_p2(contents):
    barcode = "".join(contents)

    def test(length):
        # for a length, check every `length` character
        # e.g. for length 4, if barcode[1], barcode[1 + 4], barcode[1 + 4 + 4], etc. can't all be represented
        # by the same instruction, the length isn't valid
        for start in range(length):
            inst = None
            for i in range(start, len(barcode), length):
                if barcode[i] != "?":
                    if inst:
                        if barcode[i] != inst:
                            return False
                    else:
                        inst = barcode[i]

        return True

    # test every possible length against the barcode
    for length in range(1, len(barcode) + 1):
        if test(length):
            return length

    # unreachable
    return 0
