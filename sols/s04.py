def solve_p1(contents):
    def test(length: int, barcode: str) -> bool:
        """
        for a length, check every `length` character
        e.g. for length 4, if barcode[1], barcode[1 + 4], barcode[1 + 4 + 4], etc. can't all be represented
        by the same instruction, the length isn't valid
        """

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

    def find(barcode: str) -> int:
        """test every possible length against the barcode, returning the shortest that works"""
        for length in range(1, len(barcode) + 1):
            if test(length, barcode):
                return length

        # unreachable
        return 0

    output = 0
    for barcode in contents:
        output += find(barcode)

    return output


def solve_p2(contents):
    return solve_p1(["".join(contents)])
