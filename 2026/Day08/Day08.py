from math import ceil

FILENAME = "input.txt"
OFFSET = 100000000000000


def parse_input(data):
    seed = data[0][1]
    start = int(data[1][2])
    length = int(data[2][2])
    return {"seed": seed, "start": start, "length": length}


def calculate_steps(length, l):
    return (1 + (1 + 8 * (length - l)) ** 0.5) / 2 - 1


def calculate_length(steps, l):
    return l + steps * (steps + 1) / 2


def find_prev(position, seed_length):
    steps = ceil(calculate_steps(position, seed_length))
    return int(calculate_length(steps, seed_length)) - position + steps


def find_letter(params, position):
    while position > len(params["seed"]):
        position = find_prev(position, len(params["seed"]))
    return params["seed"][position - 1]


def solve(params):
    return "".join(
        find_letter(params, position)
        for position in range(params["start"], params["start"] + params["length"])
    )


def main():
    with open(FILENAME, "r") as input_file:
        data = [row.split() for row in input_file.read().splitlines()]
    params = parse_input(data)
    print(solve(params))
    params["start"] += OFFSET
    print(solve(params))


if __name__ == "__main__":
    main()