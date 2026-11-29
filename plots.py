"""Draws the chart used in the paper (logic depth of each adder) from results.csv."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rows = list(csv.DictReader(open("results.csv")))
bits = [4, 8, 16, 32, 64]
designs = {"rca": ("Ripple-carry", "#257de0", "o"),
           "cla": ("Carry-lookahead", "#f47230", "s"),
           "csa": ("Carry-select", "#00b894", "^")}

plt.figure(figsize=(6, 3.8))
for d, (label, color, marker) in designs.items():
    depth = [int(r["depth"]) for r in rows if r["design"] == d]
    plt.plot(bits, depth, color=color, marker=marker, linewidth=2, markersize=7, label=label)
plt.xscale("log", base=2)
plt.xticks(bits, bits)
plt.xlabel("Adder size (bits)")
plt.ylabel("Logic depth (gates on longest path)")
plt.title("Logic depth of the three adders")
plt.grid(axis="y", color="#e6e6e6")
plt.legend(frameon=False)
plt.gca().spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("depth.png", dpi=200)
print("Saved depth.png")
