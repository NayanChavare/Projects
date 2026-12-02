import csv


class Parcel:
    """One parcel that has to be delivered."""

    def __init__(self, parcel_id, dest, weight, priority, deadline):
        self.parcel_id = parcel_id    # e.g. P001
        self.dest = dest              # node id of the customer in the graph
        self.weight = weight          # kg (integer so the DP table works)
        self.priority = priority      # 1 (low) to 5 (very high)
        self.deadline = deadline      # hours left before the deadline
        # "value" is what the knapsack tries to maximise.
        # Higher priority and a closer deadline give a higher value.
        self.value = priority * 10 + max(0, 48 - deadline) // 4

    def __repr__(self):
        return (f"Parcel({self.parcel_id}, dest={self.dest}, w={self.weight}kg, "
                f"pr={self.priority}, dl={self.deadline}h, value={self.value})")


def sort_key(p):
    """Earliest deadline first. If deadlines are equal, higher priority first."""
    return (p.deadline, -p.priority)


def load_parcels(path):
    parcels = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            parcels.append(Parcel(row["parcel_id"], int(row["dest_node"]),
                                  int(row["weight_kg"]), int(row["priority"]),
                                  int(row["deadline_hr"])))
    return parcels
