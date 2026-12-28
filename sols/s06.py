import math
from sols import dist
from collections import defaultdict


def read_connections(contents: list[str]) -> dict[int, set[int]]:
    connections = defaultdict(set)
    for line in contents:
        [node, neighbors] = line.split("-", 2)
        node = int(node)

        for neighbor in neighbors.split(","):
            neighbor = int(neighbor)
            connections[node].add(neighbor)
            connections[neighbor].add(node)

    return connections


def solve_p1(contents):
    connections = read_connections(contents)

    # repeatedly remove all edge nodes of the square until only the center remains
    edges = set()

    while len(connections) > 1:
        # mark all edge nodes and remove them from dict
        for id, neighbors in list(connections.items()):
            if len(neighbors) == 4:
                continue
            edges.add(id)
            connections.pop(id)

        # remove connections to edge nodes
        for neighbors in connections.values():
            neighbors -= edges

    middle, _ = connections.popitem()
    return middle


def solve_p2(contents):
    connections = read_connections(contents)
    n = int(math.sqrt(len(connections)))
    print("n", n)

    # STEP 1: create grid from edges based on connections
    grid: list[list[int | None]] = [[None] * n for _ in range(n)]

    def build_grid():
        curr_node = 0
        r = 0  # current "radius" we are at while inserting

        next_r_r1 = 0
        for _ in range(n // 2):
            this_loop = set()
            # print(grid)
            # find corner: off of where we finished in previous loop, or a random corner
            if curr_node:
                # print(f"curr node: {curr_node}")
                # print("connections", connections[curr_node])
                # start = connections[curr_node].pop()
                start = curr_node
            else:
                start = None
                for id, neighbors in connections.items():
                    if len(neighbors) == 2:
                        start = id
                        # print("start", start)
                assert start, f"no corner found at r: {r}; connections: {connections}"

            curr_node = start
            x, y = r, r
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                for i in range(n - r * 2 - 1):
                    print(r, i, x, y)
                    grid[x][y] = curr_node
                    this_loop.add(curr_node)

                    # if at the end of our loop, don't go next.
                    # instead go inside
                    if x == r + 1 and y == r:
                        # print("end loop, curr =", curr_node)
                        # print("neighbors:", connections[curr_node])
                        # print("existing in connections:", list(connections.keys()))
                        for neighbor in connections[curr_node]:
                            # inside neighbor is the only one not removed from connections
                            if neighbor not in connections:
                                continue

                            del connections[curr_node]
                            curr_node = neighbor
                            break
                        break

                    # find next edge
                    next = 0

                    # if we are at (r, r) in an inner ring, get the correct next based on outer ring
                    if r > 0 and x == r and y == r:
                        next = next_r_r1
                    # otherwise, only one curr_node's edges will have < 4 connections
                    else:
                        for neighbor in connections[curr_node]:
                            # if we are at (r, r+2), its inner neighbor will be at the next (r, r+1).
                            # keep track of it so inner rings' directions don't get swapped.
                            if (
                                x == r
                                and y == r + 2
                                and len(connections[neighbor]) == 4
                            ):
                                print("next neighbor: ", neighbor)
                                next_r_r1 = neighbor

                            # neighbor not in connections: previous edge
                            # len(connections[neighbor]) == 4: not an edge, is inside
                            if (
                                neighbor not in connections
                                or len(connections[neighbor]) == 4
                            ):
                                continue
                            next = neighbor
                    print(next)
                    connections[next].remove(
                        curr_node
                    )  # remove new edge's connections to curr_node
                    del connections[curr_node]
                    curr_node = next

                    x += dx
                    y += dy


            # remove all connections to this loop, so that next loop are now edges with <4 connections
            for node in connections:
                connections[node] -= this_loop

            r += 1

        middle, _ = connections.popitem()
        grid[n // 2][n // 2] = middle

    build_grid()
    # pprint.pp(grid)
    # print(*grid, sep="\n")
    # print(grid)

    # STEP 2: with the grid, calculate 3 distances from 3 points and solve for location
    # provided consts: given lights and their true locations
    P1 = 1
    P2 = 2
    P3 = 3
    P1_TRUE = (47, 30)
    P2_TRUE = (29, 59)
    P3_TRUE = (56, 35)
    GOAL = 2026
    # P1 = 1
    # P2 = 2
    # P3 = 3
    # P1_TRUE = (11, 20)
    # P2_TRUE = (10, 18)
    # P3_TRUE = (12, 20)
    # GOAL = 7

    # calculate grid -> true scale
    a_grid = b_grid = c_grid = goal_grid = ()
    for x in range(n):
        for y in range(n):
            if grid[x][y] == P1:
                a_grid = (x, y)
            if grid[x][y] == P2:
                b_grid = (x, y)
            if grid[x][y] == P3:
                c_grid = (x, y)
            if grid[x][y] == GOAL:
                goal_grid = (x, y)
    assert a_grid != (), "point A not found"
    assert b_grid != (), "point B not found"
    assert c_grid != (), "point C not found"
    assert goal_grid != (), "goal point not found"

    scale = dist(P1_TRUE, P2_TRUE) / dist(a_grid, b_grid)

    # calculate true distances from each point
    d1 = dist(a_grid, goal_grid) * scale
    d2 = dist(b_grid, goal_grid) * scale
    d3 = dist(c_grid, goal_grid) * scale

    # setup 3 circle equations, expand and subtract to make 2 linear equations
    # Ax + By = C
    # Dx + Ey = F
    x1, y1 = P1_TRUE
    x2, y2 = P2_TRUE
    x3, y3 = P3_TRUE
    A = 2 * (x2 - x1)
    B = 2 * (y2 - y1)
    C = d1 * d1 - d2 * d2 - x1 * x1 + x2 * x2 - y1 * y1 + y2 * y2
    D = 2 * (x3 - x2)
    E = 2 * (y3 - y2)
    F = d2 * d2 - d3 * d3 - x2 * x2 + x3 * x3 - y2 * y2 + y3 * y3

    # use Cramer's rule to solve for goal x and y
    goal_x = (C * E - F * B) / (A * E - B * D)
    goal_y = (A * F - C * D) / (A * E - B * D)

    return f"{int(goal_x)},{int(goal_y)}"
