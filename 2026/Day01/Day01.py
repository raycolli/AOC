from collections import Counter
from math import prod

with open("input.txt", "r") as file:
    ids = [int(line.strip()) for line in file if line.strip()]

counts = Counter(ids)

# Part 1: Multiply the three most common IDs
most_common = counts.most_common(3)
part1 = prod(id_number for id_number, count in most_common)

print("Part 1:", part1)

# Part 2: Multiply the three least common IDs
least_common = sorted(counts.items(), key=lambda item: item[1])[:3]
part2 = prod(id_number for id_number, count in least_common)

print("Part 2:", part2)