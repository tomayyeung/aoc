import itertools
from dataclasses import dataclass

type Button = Append | Mul | Div | Replace | Oct | Bksp


@dataclass(frozen=True)
class Append:
    a: int


@dataclass(frozen=True)
class Mul:
    a: int


@dataclass(frozen=True)
class Div:
    a: int


@dataclass(frozen=True)
class Replace:
    a: int
    b: int


@dataclass(frozen=True)
class Oct:
    pass


@dataclass(frozen=True)
class Bksp:
    pass


def read_buttons(contents: list[str]) -> list[Button]:
    """from input, read a list of Button types"""
    buttons_str: list[str] = contents[0].split(" ")

    buttons: list[Button] = []
    for s in buttons_str:
        if s[1] == "*":
            buttons.append(Mul(int(s[2:-1])))
        elif s[1] == "/":
            buttons.append(Div(int(s[2:-1])))
        elif s[1] == "o":
            buttons.append(Oct())
        elif s[1] == "b":
            buttons.append(Bksp())
        elif (idx := s.find("->")) != -1:
            buttons.append(Replace(int(s[1:idx]), int(s[idx + 2 : -1])))
        else:
            buttons.append(Append(int(s[1:-1])))

    return buttons


def apply_button(x: int, button: Button) -> int:
    """return the result of applying `button` to `x`"""
    match button:
        case Append(a):
            x = x * 10 + a
        case Mul(a):
            x *= a
        case Div(a):
            x //= a
        case Replace(a, b):
            new_x = 0
            for c in str(x):
                new_x *= 10
                new_x += int(c) if int(c) != a else b
            x = new_x
        case Oct():
            x = int(f"{x:o}")
        case Bksp():
            x //= 10

    return x


def solve_p1(contents):
    buttons = read_buttons(contents)

    possible = set()
    for n in range(4):  # at most 3 button presses
        for combo in itertools.product(buttons, repeat=n):
            x = 0

            for button in combo:
                x = apply_button(x, button)

            possible.add(x)

    return sum(possible)


def solve_p2(contents):
    buttons = read_buttons(contents)
    possible = set()
    worklist = [0]

    while worklist:
        x = worklist.pop()
        possible.add(x)

        for button in buttons:
            if (new_x := apply_button(x, button)) < 10000 and (new_x not in possible):
                worklist.append(new_x)

    return sum(possible)
