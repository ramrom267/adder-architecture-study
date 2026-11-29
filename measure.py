"""Measure gate count and logic depth (longest topological path, unit-delay
model) for each adder under three conditions, using Yosys + ABC.

  structural : the design exactly as written (dead-logic removal only)
  area       : Yosys' default ABC gate-mapping script (size-oriented)
  delay      : depth-oriented ABC script (AIG balancing + rewriting + map)

All conditions map to 2-input AND/OR/XOR gates plus inverters.
Baseline 'beh' = behavioural `a + b + cin`, left to Yosys to implement
(not meaningful in the structural condition, so skipped there).
Every optimized netlist is re-proven equivalent to a + b + cin.
"""
import csv
import re
import subprocess

N = [4, 8, 16, 32, 64]
DESIGNS = ["rca", "cla", "csa", "beh"]
DELAY_SCRIPT = "+strash;dch;balance;rewrite;balance;rewrite -z;balance;map;topo"
FLOWS = {
    "structural": "proc; opt_clean; techmap; opt_clean",
    "area": "synth -flatten -noabc -top {t}; abc -g AND,OR,XOR; opt_clean",
    "delay": f'synth -flatten -noabc -top {{t}}; abc -g AND,OR,XOR -script "{DELAY_SCRIPT}"; opt_clean',
}


def run(script):
    return subprocess.run(["yosys", "-p", script], capture_output=True, text=True).stdout


def measure(d, n, cond):
    t = f"{d}{n}"
    out_v = f"out/{t}_{cond}.v"
    log = run(f"read_verilog v/{t}.v; hierarchy -top {t}; " + FLOWS[cond].format(t=t) +
              f"; stat; ltp -noff; write_verilog -noattr {out_v}")
    gates = int(re.findall(r"Number of cells:\s+(\d+)", log)[-1])
    depth = int(re.findall(r"Longest topological path in \S+ \(length=(\d+)\)", log)[-1])
    types = {k: int(v) for k, v in re.findall(r"\$_(\w+)_\s+(\d+)", log)}
    # re-prove the measured netlist against a + b + cin
    proof = run(f"read_verilog {out_v} v/ref{n}.v; proc; flatten; "
                f"miter -equiv -flatten -make_assert ref{n} {t} m; hierarchy -top m; "
                f"sat -verify -prove-asserts m")
    ok = "SUCCESS" in proof
    return dict(design=d, bits=n, condition=cond, gates=gates, depth=depth,
                area_delay=gates * depth, AND=types.get("AND", 0), OR=types.get("OR", 0),
                XOR=types.get("XOR", 0), NOT=types.get("NOT", 0), proven_correct=ok)


if __name__ == "__main__":
    import os
    os.makedirs("out", exist_ok=True)
    rows = []
    for n in N:
        with open(f"v/beh{n}.v", "w") as fh:
            fh.write(open(f"v/ref{n}.v").read().replace(f"ref{n}", f"beh{n}"))
        for d in DESIGNS:
            for cond in FLOWS:
                if d == "beh" and cond == "structural":
                    continue
                rows.append(measure(d, n, cond))
                print(rows[-1])
    with open("results.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("Yosys:", subprocess.run(["yosys", "-V"], capture_output=True, text=True).stdout.strip())
