
from collections import defaultdict, deque

with open("input.txt") as file:
    lines = [line.strip() for line in file if line.strip()]

graph = defaultdict(set)

for line in lines:
    light, connections = line.split("-", 1)
    graph[light]

    for neighbor in connections.split(","):
        graph[light].add(neighbor)
        graph[neighbor].add(light)


def distances_from(start):
    distances = {start: 0}
    queue = deque([start])

    while queue:
        current = queue.popleft()

        for neighbor in graph[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)

    return distances


# Known coordinates: (x, y)
anchors = {
    "1": (47, 30),
    "2": (29, 59),
    "3": (56, 35),
}

# Calculate graph distances from the three known lights.
anchor_distances = {
    light: distances_from(light)
    for light in anchors
}

# Find the coordinates of light 2026.
target = "2026"

if target not in graph:
    raise ValueError(f"Light {target} was not found in input.txt")

target_distances = {
    light: anchor_distances[light][target]
    for light in anchors
}

# Search the 100-by-100 coordinate grid.
candidates = []

for x in range(100):
    for y in range(100):
        matches = all(
            abs(x - anchors[light][0])
            + abs(y - anchors[light][1])
            == target_distances[light]
            for light in anchors
        )

        if matches:
            candidates.append((x, y))

if len(candidates) == 1:
    print("Light 2026 coordinates:", candidates[0])
else:
    print("Candidate coordinates:", candidates)
    print("Number of candidates:", len(candidates))
