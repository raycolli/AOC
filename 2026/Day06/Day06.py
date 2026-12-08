
from math import sqrt
from collections import deque

edges = []
lights = set()

with open("input.txt") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue

        u, vs = line.split("-", 1)
        u = int(u)
        vs = list(map(int, vs.split(",")))

        lights.add(u)
        for v in vs:
            edges.append((u, v))
            lights.add(v)

nums = sorted(lights)
N = len(nums)
M = int(sqrt(N))

if M * M != N:
    raise ValueError(f"Number of lights ({N}) is not a perfect square.")

print("Grid size:", M, "x", M)
print("Number of lights:", N)

# Map light IDs to internal zero-based indices.
MP = {num: i for i, num in enumerate(nums)}

G = [[] for _ in range(N)]

for x, y in edges:
    u = MP[x]
    v = MP[y]

    if v not in G[u]:
        G[u].append(v)
    if u not in G[v]:
        G[v].append(u)

# The four corners have exactly two neighbors.
corners = [v for v in range(N) if len(G[v]) == 2]

def ok(i, j):
    return 0 <= i < M and 0 <= j < M

# Actual puzzle coordinates are given as (x, y).
anchors = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}

# Convert the known coordinates into matrix (row, column).
# Grid rows increase downward, so row = y and column = x.
# The anchor coordinates may require a global translation or
# reflection depending on how the grid is reconstructed.
target_id = 2026

for c in corners:
    for ci in range(2):
        A = [[-1] * M for _ in range(M)]
        A[0][0] = c
        A[0][1] = G[c][ci]
        A[1][0] = G[c][ci ^ 1]

        cand = [[None] * M for _ in range(M)]
        q = deque([(0, 1), (1, 0)])

        while q:
            i, j = q.popleft()

            # Neighbors already assigned to adjacent grid cells.
            neigh = []
            for di, dj in [
                (-1, 0), (1, 0), (0, -1), (0, 1)
            ]:
                ni, nj = i + di, j + dj
                if ok(ni, nj) and A[ni][nj] != -1:
                    neigh.append(A[ni][nj])

            # Candidate lights must connect to the current light
            # and must not duplicate an assigned neighbor.
            poss = [
                v for v in G[A[i][j]]
                if v not in neigh
            ]

            for di, dj in [
                (-1, 0), (1, 0), (0, -1), (0, 1)
            ]:
                ni, nj = i + di, j + dj

                if not ok(ni, nj) or A[ni][nj] != -1:
                    continue

                # A neighboring light must also be compatible
                # with all already assigned adjacent cells.
                compatible = []
                for v in poss:
                    valid = True

                    for ddi, ddj in [
                        (-1, 0), (1, 0), (0, -1), (0, 1)
                    ]:
                        xi, xj = ni + ddi, nj + ddj

                        if not ok(xi, xj):
                            continue

                        other = A[xi][xj]
                        if other != -1 and other not in G[v]:
                            valid = False
                            break

                    if valid:
                        compatible.append(v)

                if cand[ni][nj] is None:
                    cand[ni][nj] = compatible
                else:
                    cand[ni][nj] = [
                        v for v in cand[ni][nj]
                        if v in compatible
                    ]

                if len(cand[ni][nj]) == 1:
                    A[ni][nj] = cand[ni][nj][0]
                    q.append((ni, nj))

        # Check whether all three known lights occupy the
        # expected coordinates, allowing the grid to be oriented
        # by matching their reconstructed positions.
        positions = {}
        for i in range(M):
            for j in range(M):
                if A[i][j] != -1:
                    positions[nums[A[i][j]]] = (i, j)

        if not all(k in positions for k in anchors):
            continue

        # Test all rotations/reflections against the anchors.
        # The anchors' relative offsets must match the target.
        p1 = positions[1]
        p2 = positions[2]
        p3 = positions[3]

        def transforms(p, size):
            r, c = p
            return [
                (r, c),
                (c, size - 1 - r),
                (size - 1 - r, size - 1 - c),
                (size - 1 - c, r),
                (r, size - 1 - c),
                (size - 1 - r, c),
                (c, r),
                (size - 1 - c, size - 1 - r),
            ]

        found = False

        for orientation in range(8):
            transformed = {
                k: transforms(positions[k], M)[orientation]
                for k in anchors
            }

            # Compare relative positions, since the given
            # coordinate system can have a different origin.
            expected = {
                k: (anchors[k][1], anchors[k][0])
                for k in anchors
            }

            delta = (
                transformed[1][0] - expected[1][0],
                transformed[1][1] - expected[1][1],
            )

            if all(
                (
                    transformed[k][0] - expected[k][0],
                    transformed[k][1] - expected[k][1],
                ) == delta
                for k in anchors
            ):
                target_pos = positions.get(target_id)

                if target_pos is not None:
                    r, c = transforms(target_pos, M)[orientation]
                    print("Light 2026 coordinates:", (c, r))
                    found = True
                    break

        if found:
            break

    if found:
        break
else:
    print(
        "Could not uniquely reconstruct and orient the grid. "
        "Check the input and candidate propagation."
    )
