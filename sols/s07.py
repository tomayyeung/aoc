from dataclasses import dataclass

type Instruction = At | From | Between


@dataclass(frozen=True)
class At:
    x: int
    y: int


@dataclass(frozen=True)
class From:
    src: str
    dx: int
    dy: int


@dataclass(frozen=True)
class Between:
    a: str
    b: str


def solve_p1(contents):
    insts: dict[str, Instruction] = {}
    for line_str in contents:
        line = line_str.split(" ")
        loc = line[0]

        if line[2] == "at":
            xy = line[3].split(",")
            x = int(xy[0])
            y = int(xy[1])

            insts[loc] = At(x, y)
        elif line[3] == "from":
            src = line[4]
            dxy = line[2].split(",")
            dx = int(dxy[0])
            dy = int(dxy[1])

            insts[loc] = From(src, dx, dy)
        else:
            a = line[3]
            b = line[5]

            insts[loc] = Between(a, b)

    def find(goal: str) -> tuple[int, int]:
        """with the instructions, recursively find `goal`"""
        if goal not in insts:
            raise ValueError(f"goal {goal} not defined in instructions")

        match insts[goal]:
            case At(x, y):
                return (x, y)
            case From(src, dx, dy):
                x, y = find(src)
                return (x + dx, y + dy)
            case Between(a, b):
                x1, y1 = find(a)
                x2, y2 = find(b)
                return (
                    (x1 + x2) // 2,
                    (y1 + y2) // 2,
                )  # assume all coordinates are at integers

    xy = find("SHOVEL")
    return f"{xy[0]},{xy[1]}"
