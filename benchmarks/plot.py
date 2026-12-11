import csv
from collections import defaultdict

import matplotlib.pyplot as plt

data = defaultdict(list)
with open("benchmarks/results.csv") as f:
    for row in csv.DictReader(f):
        data[row["solver"]].append((int(row["n"]), float(row["avg_time_s"])))

for name, pts in data.items():
    pts.sort()
    plt.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=name)

plt.yscale("log")
plt.xlabel("variables (random 3-SAT, ratio 4.26)")
plt.ylabel("avg solve time (s)")
plt.legend()
plt.title("Solver comparison")
plt.savefig("benchmarks/plot.png", dpi=150)
print("saved benchmarks/plot.png")