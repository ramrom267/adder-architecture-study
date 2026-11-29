"""Counts the gates and the logic depth (gates on the longest path) of every adder with Yosys,
and saves the numbers in results.csv."""
import csv
import re
import subprocess

rows = []
for design in ["rca", "cla", "csa"]:
    for bits in [4, 8, 16, 32, 64]:
        name = f"{design}{bits}"
        script = (f"read_verilog v/{name}.v; hierarchy -top {name}; proc; opt_clean; "
                  f"techmap; opt_clean; stat; ltp -noff")
        log = subprocess.run(["yosys", "-p", script], capture_output=True, text=True).stdout
        gates = int(re.findall(r"Number of cells:\s+(\d+)", log)[-1])
        depth = int(re.findall(r"\(length=(\d+)\)", log)[-1])
        rows.append({"design": design, "bits": bits, "gates": gates, "depth": depth})
        print(f"{name}: {gates} gates, depth {depth}")

with open("results.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["design", "bits", "gates", "depth"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
print("Saved results.csv")
