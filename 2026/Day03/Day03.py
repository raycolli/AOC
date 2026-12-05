from re import finditer

with open('input.txt') as input:
    puzzle_input: list[str] = [i.strip() for i in input]

length: int = len(puzzle_input)
width: int = len(puzzle_input[0])

tree_positions: list[complex] = [
    complex(*divmod(i, width)[::-1])
    for i in (i.start() for i in finditer('#', ''.join(puzzle_input)))
]
tree_set: set[complex] = set(tree_positions)


def count_squares(count_rotated: bool) -> int:
    square_count: int = 0

    for i in range(len(tree_positions)):
        for j in range(i + 1, len(tree_positions)):
            if count_rotated and (
                tree_positions[j].real < tree_positions[i].real
                or tree_positions[j].imag <= tree_positions[i].imag
            ):
                continue

            if not count_rotated and tree_positions[j].imag != tree_positions[i].imag:
                break

            delta = tree_positions[j] - tree_positions[i]

            other_coords = {
                tree_positions[i] + delta * 1j,
                tree_positions[i] + delta * 1j + delta,
            }

            if other_coords <= tree_set:
                square_count += 1

    return square_count


def part1():
    return count_squares(count_rotated=False)


def part2():
    return count_squares(count_rotated=True)


print(part1(), part2())