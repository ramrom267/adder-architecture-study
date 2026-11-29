"""Second check, without Yosys: simulate every adder in Python and compare with a + b + cin.
4-bit and 8-bit adders are tested with every possible input, bigger ones with 5,000 random inputs."""
import itertools
import random
from gen import Netlist, DESIGNS

random.seed(2026)


def simulate(design, n, a, b, cin):
    nl = Netlist()
    A = [f"a{i}" for i in range(n)]
    B = [f"b{i}" for i in range(n)]
    S, cout = DESIGNS[design](nl, A, B, "cin")
    value = {"0": 0, "1": 1, "cin": cin}
    for i in range(n):
        value[f"a{i}"] = (a >> i) & 1
        value[f"b{i}"] = (b >> i) & 1
    for op, out, x, y in nl.gates:
        if op == "not":
            value[out] = 1 - value[x]
        elif op == "and":
            value[out] = value[x] & value[y]
        elif op == "or":
            value[out] = value[x] | value[y]
        else:
            value[out] = value[x] ^ value[y]
    result = sum(value[s] << i for i, s in enumerate(S))
    return result + (value[cout] << n)


for design in ["rca", "cla", "csa"]:
    for n in [4, 8, 16, 32, 64]:
        if n <= 8:
            tests = list(itertools.product(range(2 ** n), range(2 ** n), [0, 1]))
        else:
            tests = [(random.getrandbits(n), random.getrandbits(n), random.getrandbits(1)) for _ in range(5000)]
        errors = sum(simulate(design, n, a, b, c) != a + b + c for a, b, c in tests)
        print(f"{design}{n}: {len(tests)} tests, {errors} errors")
