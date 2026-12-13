import itertools


def solve_p1(contents):
    def test(instructions: str, barcode: str) -> bool:
        """returns true if given instructions can generate the barcode, false otherwise"""

        for i, c in enumerate(barcode):
            inst = instructions[i % len(instructions)]
            if inst != c and c != '?':
                return False

        return True

    def find(barcode):
        """test every possible instruction against the barcode for every length from 1 up to barcode length"""
        for length in range(1, len(barcode)+1):
            for instructions in itertools.product(colors, repeat=length):
                if test(''.join(instructions), barcode):
                    return length

        # unreachable
        return 0


    colors = "roygbv"

    output = 0

    for barcode in contents:
        output += find(barcode)

    return output