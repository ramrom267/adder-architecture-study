"""Independent check (no Yosys): evaluate each generated netlist in Python
on exhaustive (n<=8) or 5,000 random input vectors and compare to a+b+cin."""
import random, re, itertools, sys
sys.path.insert(0, '.')
from gen import Netlist, DESIGNS
random.seed(2026)
def run(design, n, a, b, cin):
    nl = Netlist(); A=[f"a{i}" for i in range(n)]; B=[f"b{i}" for i in range(n)]
    S, co = DESIGNS[design](nl, A, B, "cin")
    val = {"0":0,"1":1,"cin":cin, **{f"a{i}":(a>>i)&1 for i in range(n)}, **{f"b{i}":(b>>i)&1 for i in range(n)}}
    for op,w,x,y in nl.gates:
        val[w] = (1-val[x]) if op=="not" else (val[x]&val[y] if op=="and" else val[x]|val[y] if op=="or" else val[x]^val[y])
    return sum(val[s]<<i for i,s in enumerate(S)) | (val[co]<<n)
for d in DESIGNS:
    for n in (4,8,16,32,64):
        vecs = list(itertools.product(range(2**n), range(2**n), (0,1))) if n<=8 else \
               [(random.getrandbits(n), random.getrandbits(n), random.getrandbits(1)) for _ in range(5000)]
        bad = sum(run(d,n,a,b,c) != a+b+c for a,b,c in vecs)
        print(f"{d}{n}: {len(vecs)} vectors, {bad} mismatches")
