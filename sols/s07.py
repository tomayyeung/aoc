import copy
from collections import defaultdict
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


def find_from_contents(contents: list[str], goal: str):
    """given the contents of the input, find `goal`"""
    insts: dict[str, set[Instruction]] = defaultdict(set)
    locs: dict[str, tuple[int, int]] = {}  # finalized locs
    diffs: dict[str, set[tuple[str, int, int]]] = defaultdict(
        set
    )  # A is +1,-1 from B -> {A: (B, 1, -1), B: (A, -1, 1)}
    betweens: dict[str, set[tuple[str, str]]] = defaultdict(
        set
    )  # A is between B and C -> {A: (B, C)}
    acrosses: dict[str, set[tuple[str, str]]] = defaultdict(
        set
    )  # A is between B and C -> {B: (A, C), C: (A, B)}

    for line_str in contents:
        line = line_str.split(" ")
        loc = line[0]

        if line[2] == "at":
            xy = line[3].split(",")
            x = int(xy[0])
            y = int(xy[1])

            locs[loc] = (x, y)
        elif line[3] == "from":
            src = line[4]
            dxy = line[2].split(",")
            dx = int(dxy[0])
            dy = int(dxy[1])

            insts[loc].add(From(src, dx, dy))
            diffs[loc].add((src, dx, dy))
            diffs[src].add((loc, -dx, -dy))
        else:
            a = line[3]
            b = line[5]

            insts[loc].add(Between(a, b))
            betweens[loc].add((a, b))
            acrosses[a].add((loc, b))
            acrosses[b].add((loc, a))

    def cnt_insns(insts_dict, x):
        if x in insts_dict:
            return insts_dict[x]
        else:
            return None

    def find(
        insts_rec: dict[str, set[Instruction]], goal: str
    ) -> tuple[int, int] | None:
        """with only the passed in instructions, recursively find `goal`"""
        print("looking for:", goal)
        print(cnt_insns(insts_rec, goal))

        if goal not in locs:
            if goal in insts_rec:
                for inst in insts_rec[goal]:
                    # remove circular dependencies
                    insts_copy = copy.deepcopy(insts_rec)
                    insts_copy[goal].remove(inst)

                    match inst:
                        # GOAL is dx, dy from SRC
                        case From(src, dx, dy):
                            # find SRC, calculate GOAL from it
                            if xy := find(insts_copy, src):
                                src_x, src_y = xy
                                locs[goal] = (src_x + dx, src_y + dy)
                            # or if OTHER is between GOAL and SRC, we can calculate off of that
                            else:
                                for mid, across in acrosses[goal]:
                                    if across == src and (
                                        mid_xy := find(insts_copy, mid)
                                    ):
                                        mid_x, mid_y = mid_xy
                                        locs[goal] = (mid_x + dx // 2, mid_y + dy // 2)
                                        locs[src] = (mid_x - dx // 2, mid_y - dy // 2)
                        # GOAL is between A and B
                        case Between(a, b):
                            # find A and find B, calculate GOAL from it
                            if (axy := find(insts_copy, a)) and (
                                bxy := find(insts_copy, b)
                            ):
                                ax, ay = axy
                                bx, by = bxy
                                locs[goal] = (
                                    (ax + bx) // 2,
                                    (ay + by) // 2,
                                )  # assume all coordinates are at integers
                            # # or if GOAL is dx, dy from A or from B, we can calculate off of that
                            # else:
                            #     for (other, dx, dy) in diffs[goal]:
                            #         if other == a:
                            #             locs[goal] =
                        case At(_):
                            # unreachable
                            pass

            # if goal isn't found after checking instruction definitions, search from instruction usages
            if goal not in locs:
                print("not in insts directly")
                # goal is used in a definition of something else known
                find_from_def(insts_rec, goal)
        else:
            print("known location")

        if goal in locs:
            return locs[goal]
        else:
            return None

    def find_from_def(
        insts_rec: dict[str, set[Instruction]], goal: str
    ) -> tuple[int, int] | None:
        """
        search for `goal` by looking through all instructions to see if they use it.
        if so, calculate from that.
        """

        def find_from_inst(inst, inst_key, to_find):
            """
            given an instruction containing `goal`, copy `insts_rec`, remove the instruction, and recursively
            find `to_find`
            """
            insts_copy = copy.deepcopy(insts_rec)
            print("removing", inst)
            insts_copy[inst_key].remove(inst)
            if len(insts_copy[inst_key]) == 0:
                del insts_copy[inst_key]
            return find(insts_copy, to_find)

        for loc, insts in insts_rec.items():
            for inst in insts:
                match inst:
                    case From(src, dx, dy):
                        # LOC is dx,dy from GOAL
                        # find LOC, calculate GOAL from it
                        if src == goal:
                            if xy := find_from_inst(inst, loc, loc):
                                x, y = xy
                                locs[goal] = (x - dx, y - dy)
                                return locs[goal]
                            # or if OTHER is between LOC and GOAL, we can calculate off of that
                            else:
                                for mid, across in acrosses[goal]:
                                    if across == src and (
                                        mid_xy := find_from_inst(inst, loc, mid)
                                    ):
                                        mid_x, mid_y = mid_xy
                                        locs[goal] = (mid_x + dx // 2, mid_y + dy // 2)
                                        locs[src] = (mid_x - dx // 2, mid_y - dy // 2)
                    case Between(a, b):
                        if (
                            a == goal
                            and (xy := find_from_inst(inst, loc, loc))
                            and (bxy := find_from_inst(inst, loc, b))
                        ):
                            x, y = xy
                            bx, by = bxy
                            locs[goal] = (x - (bx - x), y - (by - y))
                            return locs[goal]
                        elif (
                            b == goal
                            and (xy := find_from_inst(inst, loc, loc))
                            and (axy := find_from_inst(inst, loc, a))
                        ):
                            x, y = xy
                            ax, ay = axy
                            locs[goal] = (x - (ax - x), y - (ay - y))
                            return locs[goal]

        return None

    if xy := find(insts, goal):
        return f"{xy[0]},{xy[1]}"


def solve_p2(contents):
    return find_from_contents(contents, "X")
