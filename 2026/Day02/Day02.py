
from collections import Counter

with open("input.txt", "r") as file:
    program = file.read().strip()

colors = "roygbv"


# Part 1: Follow the original program
position = 0
part1 = 0

for instruction in program:
    target = colors.index(instruction)
    steps = (target - position) % 6

    if steps == 0:
        steps = 6

    part1 += steps
    position = target

print("Part 1:", part1)


# Part 2: Always choose the instruction that moves farthest
remaining = Counter(program)
position = 0
part2 = 0

while sum(remaining.values()) > 0:
    for steps in range(6, 0, -1):
        target = (position + steps) % 6
        color = colors[target]

        if remaining[color] > 0:
            part2 += steps
            position = target
            remaining[color] -= 1
            break

print("Part 2:", part2)
