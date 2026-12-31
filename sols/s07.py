from collections import defaultdict
from dataclasses import dataclass
import copy, itertools
import numpy as np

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
        # print("looking for:", goal)
        # print(cnt_insns(insts_rec, goal))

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
                # print("not in insts directly")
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
            # print("removing", inst)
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


# instructions are equations, not steps to follow. locations are variables
# X is at 123,456 -> X = (123,456)
# Y is -2,+8 from X -> Y - X = (-2,8)
# Z is between X and Y -> 2Z - X - Y = 0
def solve_p2(contents):
    # variable name -> idx in system of eq
    vars = {}
    i = 0

    def get_var(var: str):
        nonlocal i
        # print("i at start:", i)
        if var in vars:
            # print("var found:", vars[var])
            pass
        else:
            # print("var not found:", i)
            vars[var] = i
            i += 1
        return vars[var]

    # setup system of eqs in standard lists first
    Ax_list = []
    Ay_list = []
    bx_list = []
    by_list = []

    def add_to_eqs(
        eq_vars: list[str],
        coeffs: list[int],
        sum_x: int,
        sum_y: int,
    ):
        """
        given variables, their coefficients (here coefficients are teh same between x and y systems), and sums,
        add to the system of equations
        """
        # print(eq_vars)
        nonlocal Ax_list, Ay_list, bx_list, by_list

        assert len(eq_vars) == len(coeffs)

        # idxs = [get_var(var) for var in eq_vars]
        idxs = []
        for var in eq_vars:
            idx = get_var(var)
            # print(idx)
            idxs.append(idx)
        # print(i)
        # print(idxs)
        # print(vars)
        eq_x = [0] * i
        eq_y = [0] * i
        for j in range(len(idxs)):
            eq_x[idxs[j]] = coeffs[j]
            eq_y[idxs[j]] = coeffs[j]

        Ax_list.append(eq_x)
        Ay_list.append(eq_y)
        bx_list.append(sum_x)
        by_list.append(sum_y)

    # read insts
    all_insts: dict[str, set[Instruction]] = defaultdict(set)
    for line_str in contents:
        line = line_str.split(" ")
        loc = line[0]

        if line[2] == "at":
            xy = line[3].split(",")
            x = int(xy[0])
            y = int(xy[1])

            all_insts[loc].add(At(x, y))
        elif line[3] == "from":
            src = line[4]
            dxy = line[2].split(",")
            dx = int(dxy[0])
            dy = int(dxy[1])

            all_insts[loc].add(From(src, dx, dy))
        else:
            a = line[3]
            b = line[5]

            all_insts[loc].add(Between(a, b))

    def add_insts_with(var: str):
        """recursively add all insts relevant to `var` into the system of equations"""
        to_delete: set[tuple[str, Instruction]] = (
            set()
        )  # mark all (lhs, inst) that directly used var to remove
        to_recurse: set[str] = set()  # mark all variables to visit next

        for lhs, insts in all_insts.items():
            for inst in insts:
                if lhs == var:
                    to_delete.add((lhs, inst))
                    match inst:
                        # VAR is at x,y
                        case At(x, y):
                            add_to_eqs([lhs], [1], x, y)
                        # VAR is dx,dy from SRC
                        case From(src, dx, dy):
                            add_to_eqs([lhs, src], [1, -1], dx, dy)
                            to_recurse.add(src)
                        # VAR is between A and B
                        case Between(a, b):
                            add_to_eqs([lhs, a, b], [2, -1, -1], 0, 0)
                            to_recurse.add(a)
                            to_recurse.add(b)
                else:
                    match inst:
                        case From(src, dx, dy):
                            # LHS is dx,dy from VAR
                            if src == var:
                                add_to_eqs([lhs, src], [1, -1], dx, dy)
                                to_delete.add((lhs, inst))
                                to_recurse.add(lhs)
                        case Between(a, b):
                            # LHS is between VAR and B
                            if a == var:
                                add_to_eqs([lhs, a, b], [2, -1, -1], 0, 0)
                                to_delete.add((lhs, inst))
                                to_recurse.add(lhs)
                                to_recurse.add(b)
                            # LHS is between A and VAR
                            elif b == var:
                                add_to_eqs([lhs, a, b], [2, -1, -1], 0, 0)
                                to_delete.add((lhs, inst))
                                to_recurse.add(lhs)
                                to_recurse.add(a)

        for lhs, inst in to_delete:
            all_insts[lhs].remove(inst)

        for next_var in to_recurse:
            add_insts_with(next_var)

    GOAL = "X"
    add_insts_with(GOAL)
    # print("vars:", vars)
    # print("Ax: ", Ax_list)
    # print(all_insts)

    assert len(Ax_list) == len(Ay_list) == len(bx_list) == len(by_list), (
        "equation lists are not all the same len"
    )

    goal_idx = vars[GOAL]

    # everything below here is lowk AI bc I forgot everything from linalg 4 sems ago
    # also am not super good w/ numpy

    Ax = np.array(list(itertools.zip_longest(*Ax_list, fillvalue=0))).T
    Ay = np.array(list(itertools.zip_longest(*Ay_list, fillvalue=0))).T
    bx = np.array(bx_list)
    by = np.array(by_list)

    def prune_system(A: np.ndarray, b: np.ndarray):
        """
        Iteratively removes variables (columns) used only once and their
        corresponding equations (rows) from Ax = b.
        """
        A = A.copy()
        b = b.copy()

        n_rows, n_cols = A.shape
        active_rows = np.ones(n_rows, dtype=bool)
        active_cols = np.ones(n_cols, dtype=bool)

        while True:
            sub_A = A[np.ix_(active_rows, active_cols)]
            col_indices = np.where(active_cols)[0]
            row_indices = np.where(active_rows)[0]

            # 1. Find columns used only once in the remaining equations
            single_nz = np.count_nonzero(sub_A, axis=0) == 1

            # 2. Protect goal from being pruned
            for idx, orig_col in enumerate(col_indices):
                if orig_col == goal_idx:
                    single_nz[idx] = False

            if not np.any(single_nz):
                break

            # 3. Find rows containing those single-use variables
            del_rows_sub = np.any(sub_A[:, single_nz] != 0, axis=1)

            # 4. Deactivate both those rows and columns
            active_rows[row_indices[del_rows_sub]] = False
            active_cols[col_indices[single_nz]] = False

        A_pruned = A[np.ix_(active_rows, active_cols)]
        b_pruned = b[active_rows]
        kept_cols = np.where(active_cols)[0]

        return A_pruned, b_pruned, kept_cols

    Ax, bx, _ = prune_system(Ax, bx)
    Ay, by, _ = prune_system(Ay, by)

    sols_x, _residuals_x, _rank, _singular_values = np.linalg.lstsq(Ax, bx, rcond=None)
    sols_x_clean = np.rint(sols_x).astype(int)
    sols_y, _residuals_y, _rank, _singular_values = np.linalg.lstsq(Ay, by, rcond=None)
    sols_y_clean = np.rint(sols_y).astype(int)

    assert np.allclose(Ax @ sols_x, bx) and np.allclose(Ay @ sols_y, by)

    return f"{sols_x_clean[goal_idx]},{sols_y_clean[goal_idx]}"
