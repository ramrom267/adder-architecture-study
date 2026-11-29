import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
rows = list(csv.DictReader(open("results.csv")))
N = [4, 8, 16, 32, 64]
COL = {"rca": "#257de0", "cla": "#f47230", "csa": "#00b894", "beh": "#f2a600"}
MK = {"rca": "o", "cla": "s", "csa": "^", "beh": "D"}
NAME = {"rca": "Ripple-carry", "cla": "Carry-lookahead", "csa": "Carry-select", "beh": "Yosys built-in (a+b)"}
TITLE = {"structural": "(a) As designed", "area": "(b) Optimized for size", "delay": "(c) Optimized for speed"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#9c9c9c", "axes.labelcolor": "#333",
                     "xtick.color": "#555", "ytick.color": "#555"})
def get(d, c, key):
    return [int(next(r for r in rows if r["design"] == d and r["condition"] == c and int(r["bits"]) == n)[key]) for n in N]
def style(ax):
    ax.set_xscale("log", base=2); ax.set_xticks(N); ax.set_xticklabels(N)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8); ax.set_axisbelow(True)
def endlabels(ax, items, xpos=64):
    items = sorted(items, key=lambda t: t[1]); last = -1e9; gap = (ax.get_ylim()[1]-ax.get_ylim()[0]) * 0.06
    for d, y in items:
        yy = max(y, last + gap); last = yy
        ax.annotate(NAME[d].split(" (")[0], (xpos, yy), xytext=(8, 0), textcoords="offset points",
                    va="center", fontsize=8.5, color="#333", annotation_clip=False)

# Figure 1: depth, three conditions
fig, axes = plt.subplots(1, 3, figsize=(12, 3.9), sharey=True)
for ax, c in zip(axes, ["structural", "area", "delay"]):
    ds = ["rca", "cla", "csa"] + ([] if c == "structural" else ["beh"])
    for d in ds:
        ax.plot(N, get(d, c, "depth"), color=COL[d], lw=2, marker=MK[d], ms=7,
                markeredgecolor="white", markeredgewidth=1.5, label=NAME[d])
    style(ax); ax.set_title(TITLE[c], loc="left", fontsize=11, color="#111"); ax.set_xlabel("Adder width (bits)")
    ax.set_ylim(0, 140)
    endlabels(ax, [(d, get(d, c, "depth")[-1]) for d in ds])
axes[0].set_ylabel("Logic depth (gates on longest path)")
h, l = axes[1].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.04))
fig.tight_layout(rect=(0, 0, 0.97, 0.93)); fig.subplots_adjust(wspace=0.45)
fig.savefig("fig/fig1_depth.png", dpi=200, bbox_inches="tight")

# Figure 2: area-delay product relative to ripple-carry
fig, ax = plt.subplots(figsize=(6, 3.9))
r = get("rca", "structural", "area_delay")
for d in ["cla", "csa"]:
    v = [x / y for x, y in zip(get(d, "structural", "area_delay"), r)]
    ax.plot(N, v, color=COL[d], lw=2, marker=MK[d], ms=7, markeredgecolor="white", markeredgewidth=1.5, label=NAME[d])
    for n, y in zip(N, v):
        if n in (8, 64): ax.annotate(f"{y:.2f}", (n, y), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8.5, color="#333")
ax.axhline(1, color="#257de0", lw=1.5, ls="--"); ax.text(4.1, 1.03, "Ripple-carry = 1.0", fontsize=8.5, color="#333")
style(ax); ax.set_ylim(0, 1.6); ax.set_xlabel("Adder width (bits)"); ax.set_ylabel("Area × delay, relative to ripple-carry")
ax.set_title("Below 1.0 = better overall trade-off than ripple-carry", loc="left", fontsize=11)
ax.legend(frameon=False, loc="lower left")
fig.tight_layout(); fig.savefig("fig/fig2_area_delay.png", dpi=200, bbox_inches="tight")
print("ok")
