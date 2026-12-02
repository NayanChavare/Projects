"""0/1 knapsack using dynamic programming (Lab: DP)."""
from itertools import combinations


def knapsack_dp(parcels, capacity):
    """Pick parcels so total weight <= capacity and total value is maximum.

    table[i][w] = best value using the first i parcels with weight limit w.
    Returns (best_value, chosen_parcels, table).
    """
    n = len(parcels)
    table = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        p = parcels[i - 1]
        for w in range(capacity + 1):
            table[i][w] = table[i - 1][w]              # skip this parcel
            if p.weight <= w:                          # or take it
                take = table[i - 1][w - p.weight] + p.value
                if take > table[i][w]:
                    table[i][w] = take

    # go backwards through the table to find which parcels were taken
    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if table[i][w] != table[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    chosen.reverse()
    return table[n][capacity], chosen, table


def knapsack_brute_force(parcels, capacity):
    """Checks every subset. Only used in tests to verify the DP (n <= ~15)."""
    best = 0
    for r in range(len(parcels) + 1):
        for combo in combinations(parcels, r):
            if sum(p.weight for p in combo) <= capacity:
                best = max(best, sum(p.value for p in combo))
    return best
