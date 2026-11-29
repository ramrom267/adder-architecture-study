# Comparing Three Binary Adders (4 to 64 bits)

Code and data for my research paper in Architecture of Computers (Vistula University, 2026).
Author: Omar Rami Rida (student ID 77230)

I compare three adder designs from the course: ripple-carry (RCA), carry-lookahead (CLA) and
carry-select (CSA). For each one I count the number of gates (size) and the number of gates on
the longest path (logic depth, which shows the speed).

## Files

- `gen.py` - builds the 15 adders (3 designs x 5 sizes) as Verilog files made of AND, OR, XOR and NOT gates
- `verify.sh` - proves with Yosys that every adder gives the right answer for all inputs
- `simcheck.py` - a second check: simulates every adder in Python
- `measure.py` - counts gates and depth with Yosys and saves them in `results.csv`
- `plots.py` - draws the chart `depth.png`
- `results.csv` - my results

## How to run it

You need Python 3 (with matplotlib) and Yosys (on Ubuntu: `sudo apt install yosys`).

```
python3 gen.py
bash verify.sh
python3 simcheck.py
python3 measure.py
python3 plots.py
```

## Results

| Bits | RCA gates | RCA depth | CLA gates | CLA depth | CSA gates | CSA depth |
|---|---|---|---|---|---|---|
| 4 | 20 | 9 | 36 | 6 | 32 | 8 |
| 8 | 40 | 17 | 75 | 11 | 70 | 13 |
| 16 | 80 | 33 | 160 | 14 | 152 | 18 |
| 32 | 160 | 65 | 323 | 19 | 316 | 28 |
| 64 | 320 | 129 | 656 | 22 | 656 | 38 |
