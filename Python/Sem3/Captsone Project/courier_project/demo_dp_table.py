"""Prints the full DP table for a tiny example so it can be checked by hand."""
from courier.models import Parcel
from courier.knapsack import knapsack_dp

parcels = [
    Parcel("A", 1, 3, 2, 30),   # weight 3
    Parcel("B", 2, 4, 5, 6),    # weight 4
    Parcel("C", 3, 2, 3, 24),   # weight 2
    Parcel("D", 4, 5, 4, 10),   # weight 5
    Parcel("E", 5, 1, 1, 40),   # weight 1
]
capacity = 10

best, chosen, table = knapsack_dp(parcels, capacity)

print("Parcels:")
for p in parcels:
    print(f"  {p.parcel_id}: weight={p.weight}  value={p.value}")
print(f"\nCapacity = {capacity} kg\n")

print("DP table (rows = parcels considered, columns = weight limit)")
print("        " + "".join(f"{w:>4}" for w in range(capacity + 1)))
for i, row in enumerate(table):
    label = "none" if i == 0 else parcels[i - 1].parcel_id
    print(f"{label:>6}  " + "".join(f"{v:>4}" for v in row))

print(f"\nBest value : {best}")
print("Chosen     : " + ", ".join(p.parcel_id for p in chosen))
print(f"Total weight: {sum(p.weight for p in chosen)} kg")
