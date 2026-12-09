# Part 1
import re


def parse_input(filename="input.txt"):
    instructions = []

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            match = re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line)
            if match:
                name, x, y = match.groups()
                instructions.append(("at", name, (int(x), int(y))))
                continue

            match = re.fullmatch(
                r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)",
                line,
            )
            if match:
                name, dx, dy, reference = match.groups()
                instructions.append(
                    ("offset", name, (int(dx), int(dy)), reference)
                )
                continue

            match = re.fullmatch(
                r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)",
                line,
            )
            if match:
                name, first, second = match.groups()
                instructions.append(("between", name, first, second))
                continue

            raise ValueError(f"Unrecognized instruction: {line}")

    return instructions


def solve(filename="input.txt"):
    instructions = parse_input(filename)
    locations = {}

    while "SHOVEL" not in locations:
        progress = False

        for instruction in instructions:
            kind = instruction[0]
            name = instruction[1]

            if name in locations:
                continue

            if kind == "at":
                locations[name] = instruction[2]
                progress = True

            elif kind == "offset":
                _, name, (dx, dy), reference = instruction

                if reference in locations:
                    x, y = locations[reference]
                    locations[name] = (x + dx, y + dy)
                    progress = True

            elif kind == "between":
                _, name, first, second = instruction

                if first in locations and second in locations:
                    x1, y1 = locations[first]
                    x2, y2 = locations[second]

                    if (x1 + x2) % 2 != 0 or (y1 + y2) % 2 != 0:
                        raise ValueError(
                            f"{name} is not at integer coordinates"
                        )

                    locations[name] = (
                        (x1 + x2) // 2,
                        (y1 + y2) // 2,
                    )
                    progress = True

        if not progress and "SHOVEL" not in locations:
            raise ValueError(
                "Cannot determine SHOVEL. Some locations may have "
                "circular dependencies or missing instructions."
            )

    return locations["SHOVEL"]


if __name__ == "__main__":
    x, y = solve()
    print(f"Answer: {x},{y}")
