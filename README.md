# Does the Optimizer Erase Adder Architecture? A 4–64-Bit Gate-Level Study

Supporting code and data for the Student Research Challenge paper by **Omar Rami Rida** (student ID 77230),
Architecture of Computers (CII3SE003CI), Vistula University, Winter Semester 2026/2027.

The study compares ripple-carry (RCA), carry-lookahead (CLA) and carry-select (CSA) adders at 4, 8, 16, 32 and 64 bits,
measuring gate count and logic depth as designed, after size-oriented optimization, and after speed-oriented optimization.

## Contents

| File / folder | What it is |
|---|---|
| `gen.py` | Generates gate-level Verilog (2-input AND/OR/XOR + NOT) for `rca`, `cla`, `csa` at any width |
| `verify.sh` | Formal SAT proof (Yosys miter) that a design equals `a + b + cin` for all inputs |
| `simcheck.py` | Independent Python simulation: exhaustive up to 8 bits, 5,000 random vectors above |
| `measure.py` | Measures gates and depth under the three conditions, re-proves every optimized netlist, writes `results.csv` |
| `plots.py` | Draws the figures in `fig/` |
| `results.csv` | Raw measurements used in the paper (55 rows) |
| `v/`, `out/`, `fig/` | Not stored here: they are regenerated exactly by the steps below (generated netlists, measured netlists, figures) |

## Requirements

- Python 3 with `numpy` and `matplotlib`
- Yosys 0.33 with `yosys-abc` (Ubuntu: `sudo apt install yosys`)

## Reproduce everything

```bash
mkdir -p v out fig
# 1. generate the 15 netlists
for d in rca cla csa; do for n in 4 8 16 32 64; do python3 gen.py $d $n v/$d$n.v; done; done
# 2. formal correctness proof (also creates the reference modules v/ref*.v)
for d in rca cla csa; do for n in 4 8 16 32 64; do bash verify.sh $d $n; done; done
# 3. independent simulation check
python3 simcheck.py
# 4. measurements (writes results.csv and out/)
python3 measure.py
# 5. figures
python3 plots.py
```

The flow is deterministic: two complete runs produced byte-identical `results.csv` files.

## Key results (64-bit adders, gates / depth)

| Design | As designed | Size-optimized | Speed-optimized |
|---|---|---|---|
| Ripple-carry | 320 / 129 | 320 / 129 | 320 / 129 |
| Carry-lookahead | 656 / 22 | 363 / 119 | 529 / 22 |
| Carry-select | 656 / 38 | 591 / 54 | 707 / 32 |
| Behavioral `a + b` | — | 351 / 127 | 507 / 25 |
