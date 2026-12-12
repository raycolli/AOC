
import sys
from pathlib import Path

sys.setrecursionlimit(100000)

OBSTRUCTION = "#"
DAMAGED = "."

SHAPES = ["|", "-", "F", "7", "L", "J"]

CONNECTS = {
    "|": 0b0101,
    "-": 0b1010,
    "F": 0b0110,
    "7": 0b1100,
    "L": 0b0011,
    "J": 0b1001,
}

PRINT_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def total_print_time(grid: list[list[str]]) -> int:
    total = 0

    for i, row in enumerate(grid):
        for j, char in enumerate(row):
            if char not in (OBSTRUCTION, DAMAGED):
                total += PRINT_TIME[char] * (1 + i + j * 1000)

    return total


def print_grid(grid: list[list[str]]) -> None:
    for row in grid:
        print("".join(row))


def is_ith_bit_set(num: int, i: int) -> bool:
    return num & (1 << i) != 0


def set_ith_bit(num: int, i: int) -> int:
    return num | (1 << i)


def opposite(direction: int) -> int:
    return (direction + 2) % 4


def connects_towards(shape: str, direction: int) -> bool:
    return shape in CONNECTS and is_ith_bit_set(
        CONNECTS[shape], direction
    )


def can_place(
    grid: list[list[str]], i: int, j: int, shape: str
) -> bool:
    possible_mask = 0
    required_mask = 0

    for direction, (di, dj) in enumerate(DIRECTIONS):
        ni, nj = i + di, j + dj

        if not (0 <= ni < len(grid) and 0 <= nj < len(grid[0])):
            continue

        neighbor = grid[ni][nj]

        if neighbor == DAMAGED:
            possible_mask = set_ith_bit(possible_mask, direction)
        elif connects_towards(neighbor, opposite(direction)):
            required_mask = set_ith_bit(required_mask, direction)

    conn = CONNECTS[shape]
    mask = possible_mask | required_mask

    return (conn & required_mask) == required_mask and (conn & ~mask) == 0


def partially_fill(grid: list[list[str]]) -> None:
    n = len(grid)
    m = len(grid[0])

    while True:
        placed = 0

        for i in range(n):
            for j in range(m):
                if grid[i][j] != DAMAGED:
                    continue

                possible_shapes = [
                    shape for shape in SHAPES
                    if can_place(grid, i, j, shape)
                ]

                if len(possible_shapes) == 1:
                    grid[i][j] = possible_shapes[0]
                    placed += 1

        if placed == 0:
            break


def part1(data: str) -> int:
    grid = [list(line) for line in data.splitlines()]
    partially_fill(grid)
    print_grid(grid)
    return total_print_time(grid)


def closes_small_loop(
    grid: list[list[str]], r: int, c: int, total_cells: int
) -> bool:
    shape = grid[r][c]
    d = next(k for k in range(4) if connects_towards(shape, k))

    i, j = r, c
    length = 0

    while True:
        i += DIRECTIONS[d][0]
        j += DIRECTIONS[d][1]
        length += 1

        if (i, j) == (r, c):
            return length != total_cells

        shape = grid[i][j]

        if shape == DAMAGED or shape == OBSTRUCTION:
            return False

        came_from = opposite(d)
        d = next(
            k for k in range(4)
            if connects_towards(shape, k) and k != came_from
        )


def fully_fill(grid: list[list[str]]) -> None:
    n = len(grid)
    m = len(grid[0])

    total_cells = sum(
        char != OBSTRUCTION
        for row in grid
        for char in row
    )

    empty = [
        (i, j)
        for i in range(n)
        for j in range(m)
        if grid[i][j] == DAMAGED
    ]

    def backtrack(idx: int) -> bool:
        if idx == len(empty):
            return True

        r, c = empty[idx]

        for shape in SHAPES:
            if not can_place(grid, r, c, shape):
                continue

            grid[r][c] = shape

            if closes_small_loop(grid, r, c, total_cells):
                grid[r][c] = DAMAGED
                continue

            if backtrack(idx + 1):
                return True

            grid[r][c] = DAMAGED

        return False

    backtrack(0)


def part2(data: str) -> int:
    grid = [list(line) for line in data.splitlines()]
    partially_fill(grid)
    fully_fill(grid)
    print_grid(grid)
    return total_print_time(grid)


def main() -> None:
    input_path = Path(__file__).with_name("input.txt")
    data = input_path.read_text().strip()

    print("Part 1:", part1(data))
    print("Part 2:", part2(data))


if __name__ == "__main__":
    main()
