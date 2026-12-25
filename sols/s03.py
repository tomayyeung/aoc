def solve_p1(contents):
    width = len(contents)
    height = len(contents[0])

    output = 0
    for x1 in range(width):
        for y1 in range(height):
            # find top left
            if contents[x1][y1] == ".":
                continue

            for x2 in range(x1 + 1, width):
                # find top right
                if contents[x2][y1] == ".":
                    continue

                # check bottom right and bottom left
                size = x2 - x1

                if y1 + size >= height:
                    continue

                if contents[x2][y1 + size] == "#" and contents[x1][y1 + size] == "#":
                    output += 1

    return output


def solve_p2(contents):
    trees = {
        (i, j)
        for i in range(len(contents))
        for j in range(len(contents[0]))
        if contents[i][j] == "#"
    }

    count = 0
    for tree1 in trees:
        for tree2 in trees:
            if tree1 == tree2:
                continue

            d0 = tree1[0] - tree2[0]
            d1 = tree1[1] - tree2[1]

            if (tree2[0] + d1, tree2[1] - d0) in trees and (
                tree1[0] + d1,
                tree1[1] - d0,
            ) in trees:
                count += 1

    # we quadrupule count squares because we count 1 for each tree corner
    # prolly a better way to do by adding to a set or sum but too lazy
    return count / 4
