from typing import Optional
import re
from fractions import Fraction
from pathlib import Path


class Instruction:
    instruction: str
    location_type: str
    location: str
    location_relative: str
    locations_between: tuple[str, str]
    relative_coords: tuple[int, int]
    location_coords: tuple[int, int]

    def __init__(self, instruction: str):
        self.instruction = instruction

        exact_match = re.fullmatch(
            r"([A-Z]+) is at (-?\d+),(-?\d+)",
            instruction,
        )

        relative_match = re.fullmatch(
            r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)",
            instruction,
        )

        between_match = re.fullmatch(
            r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)",
            instruction,
        )

        if exact_match:
            self.location_type = "exact"
            self.location = exact_match.group(1)
            self.location_coords = (
                int(exact_match.group(2)),
                int(exact_match.group(3)),
            )

        elif relative_match:
            self.location_type = "relative"
            self.location = relative_match.group(1)
            self.relative_coords = (
                int(relative_match.group(2)),
                int(relative_match.group(3)),
            )
            self.location_relative = relative_match.group(4)

        elif between_match:
            self.location_type = "between"
            self.location = between_match.group(1)
            self.locations_between = (
                between_match.group(2),
                between_match.group(3),
            )

        else:
            raise ValueError(f"Couldn't match '{instruction}'")

    def __repr__(self) -> str:
        return f"Instruction({self.instruction})"


def resolve_location(
    instructions: list[Instruction],
    location: str,
) -> tuple[int, int]:
    resolved_locations = {}

    for instruction in instructions:
        if instruction.location_type == "exact":
            resolved_locations[instruction.location] = (
                instruction.location_coords
            )

    def resolve(name: str, visiting: Optional[set[str]] = None) -> None:
        if name in resolved_locations:
            return

        if visiting is None:
            visiting = set()

        if name in visiting:
            raise ValueError(
                f"Circular dependency while resolving {name}"
            )

        visiting = visiting | {name}

        instruction = next(
            (
                item for item in instructions
                if item.location == name
            ),
            None,
        )

        if instruction is None:
            raise ValueError(f"No instruction found for {name}")

        if instruction.location_type == "relative":
            reference = instruction.location_relative
            resolve(reference, visiting)

            reference_coords = resolved_locations[reference]

            resolved_locations[name] = (
                reference_coords[0] + instruction.relative_coords[0],
                reference_coords[1] + instruction.relative_coords[1],
            )

        elif instruction.location_type == "between":
            first, second = instruction.locations_between

            resolve(first, visiting)
            resolve(second, visiting)

            first_coords = resolved_locations[first]
            second_coords = resolved_locations[second]

            resolved_locations[name] = (
                (first_coords[0] + second_coords[0]) // 2,
                (first_coords[1] + second_coords[1]) // 2,
            )

    resolve(location)

    return resolved_locations[location]


def part1(data: str) -> str:
    instructions = [
        Instruction(line)
        for line in data.splitlines()
        if line.strip()
    ]

    shovel_location = resolve_location(instructions, "SHOVEL")

    return f"{shovel_location[0]},{shovel_location[1]}"


class Equation:
    coeffs: dict[str, Fraction]
    consts: tuple[Fraction, Fraction]

    def __init__(self, instruction: Instruction) -> None:
        if instruction.location_type == "exact":
            self.coeffs = {
                instruction.location: Fraction(1)
            }
            self.consts = (
                Fraction(instruction.location_coords[0]),
                Fraction(instruction.location_coords[1]),
            )

        elif instruction.location_type == "relative":
            self.coeffs = {
                instruction.location: Fraction(1),
                instruction.location_relative: Fraction(-1),
            }
            self.consts = (
                Fraction(instruction.relative_coords[0]),
                Fraction(instruction.relative_coords[1]),
            )

        elif instruction.location_type == "between":
            self.coeffs = {
                instruction.location: Fraction(2),
                instruction.locations_between[0]: Fraction(-1),
                instruction.locations_between[1]: Fraction(-1),
            }
            self.consts = (Fraction(0), Fraction(0))

        else:
            raise ValueError(
                f"Unknown instruction '{instruction}'"
            )


Row = tuple[
    dict[str, Fraction],
    tuple[Fraction, Fraction],
]


def subtract(row: Row, factor: Fraction, other: Row) -> Row:
    coeffs = dict(row[0])
    consts = row[1]

    other_coeffs, other_consts = other

    for name, value in other_coeffs.items():
        new_value = coeffs.get(name, Fraction(0)) - factor * value

        if new_value == 0:
            coeffs.pop(name, None)
        else:
            coeffs[name] = new_value

    return coeffs, (
        consts[0] - factor * other_consts[0],
        consts[1] - factor * other_consts[1],
    )


def solve_equations(
    equations: list[Equation],
    location: str,
) -> tuple[int, int]:
    def solve(equations: list[Equation]) -> dict[str, Row]:
        pivots: dict[str, Row] = {}

        for equation in equations:
            row: Row = (
                dict(equation.coeffs),
                equation.consts,
            )

            for name in list(row[0]):
                if name in pivots:
                    row = subtract(
                        row,
                        row[0].get(name, Fraction(0)),
                        pivots[name],
                    )

            coeffs, consts = row

            if not coeffs:
                if consts != (Fraction(0), Fraction(0)):
                    raise ValueError(
                        "The equations contain conflicting constraints."
                    )
                continue

            pivot = next(iter(coeffs))
            scale = coeffs[pivot]

            row = (
                {
                    name: value / scale
                    for name, value in coeffs.items()
                },
                (
                    consts[0] / scale,
                    consts[1] / scale,
                ),
            )

            for name, other in list(pivots.items()):
                if pivot in other[0]:
                    pivots[name] = subtract(
                        other,
                        other[0][pivot],
                        row,
                    )

            pivots[pivot] = row

        return pivots

    pivots = solve(equations)

    if location not in pivots:
        raise ValueError(
            f"Could not uniquely determine the coordinates of {location}"
        )

    x, y = pivots[location][1]

    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(
            f"{location} has non-integer coordinates: ({x}, {y})"
        )

    return int(x), int(y)


def part2(data: str) -> str:
    instructions = [
        Instruction(line)
        for line in data.splitlines()
        if line.strip()
    ]

    equations = [
        Equation(instruction)
        for instruction in instructions
    ]

    x_location = solve_equations(equations, "X")

    return f"{x_location[0]},{x_location[1]}"


def main() -> None:
    input_path = Path(__file__).with_name("input.txt")
    data = input_path.read_text().strip()

    print("Part 1:", part1(data))
    print("Part 2:", part2(data))


if __name__ == "__main__":
    main()
