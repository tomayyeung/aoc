import argparse
import importlib

# parse args
parser = argparse.ArgumentParser()
parser.add_argument(
    "q", help="the question to solve, formatted as {{day}}.{{part}}, e.g. 2.1"
)
parser.add_argument(
    "-t",
    "--test",
    help="run on sample input, stored in sample/sample{{day}}.txt",
    action="store_true",
)
parser.add_argument(
    "-i", "--input", help="run on provided input file, stored in sample/{{INPUT}}.txt"
)
args = parser.parse_args()

# read q
q = args.q.split(".")
assert len(q) == 2, "question id not formatted correctly"

# read day and part from q
try:
    day = f"{int(q[0]):02d}"
except ValueError:
    raise ValueError("day must be an integer") from None

part = f"{q[1]}"
assert part == "1" or part == "2", "advent of code q's are either part 1 or part 2"

# get matching solve function
try:
    mod = importlib.import_module(f"sols.s{day}")
    solve = getattr(mod, f"solve_p{part}")
except ValueError:
    raise ValueError("solve function not found for the given question") from None

# open file and call solve
if args.input:
    filename = f"sample/{args.input}"
elif args.test:
    filename = f"sample/sample{day}.txt"
else:
    filename = f"input/input{day}.txt"

with open(filename) as f:
    contents = [line.rstrip("\n") for line in f]
    print(solve(contents))
