"""Gate-level netlist generator for three N-bit adder architectures.

Every design is built only from 2-input AND, OR, XOR gates and NOT gates.
Constants are folded at generation time and identical gates are shared
(structural hashing), applied identically to all designs.

Usage:
  python3 gen.py              -> writes all 15 adders into the folder v/
  python3 gen.py rca 8 x.v    -> writes one adder (design = rca, cla or csa)
"""
import math
import sys


class Netlist:
    def __init__(self):
        self.gates = []          # (op, out, a, b)
        self.cache = {}
        self.k = 0

    def _new(self, op, a, b=None):
        key = (op, a, b) if op == "not" else (op,) + tuple(sorted((a, b)))
        if key in self.cache:
            return self.cache[key]
        self.k += 1
        w = f"w{self.k}"
        self.gates.append((op, w, a, b))
        self.cache[key] = w
        return w

    # constant-folding gate constructors ("0"/"1" are constants)
    def NOT(self, a):
        if a in ("0", "1"):
            return "1" if a == "0" else "0"
        return self._new("not", a)

    def AND(self, a, b):
        if "0" in (a, b):
            return "0"
        if a == "1":
            return b
        if b == "1" or a == b:
            return a
        return self._new("and", a, b)

    def OR(self, a, b):
        if "1" in (a, b):
            return "1"
        if a == "0":
            return b
        if b == "0" or a == b:
            return a
        return self._new("or", a, b)

    def XOR(self, a, b):
        if a == "0":
            return b
        if b == "0":
            return a
        if a == "1":
            return self.NOT(b)
        if b == "1":
            return self.NOT(a)
        return self._new("xor", a, b)

    def tree(self, op, xs):
        """Balanced tree of 2-input gates (depth ceil(log2 len))."""
        xs = list(xs)
        f = self.AND if op == "and" else self.OR
        while len(xs) > 1:
            nxt = [f(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]
            if len(xs) % 2:
                nxt.append(xs[-1])
            xs = nxt
        return xs[0]

    def MUX(self, s, x0, x1):
        return self.OR(self.AND(s, x1), self.AND(self.NOT(s), x0))


# ---------------------------------------------------------------- designs
def full_adder(nl, a, b, c):
    p = nl.XOR(a, b)
    s = nl.XOR(p, c)
    cout = nl.OR(nl.AND(a, b), nl.AND(p, c))
    return s, cout


def ripple(nl, A, B, cin):
    S, c = [], cin
    for a, b in zip(A, B):
        s, c = full_adder(nl, a, b, c)
        S.append(s)
    return S, c


def rca(nl, A, B, cin):
    return ripple(nl, A, B, cin)


def lookahead_carries(nl, g, p, cin):
    """Flat (two-level) lookahead for a group of <=4 (g,p) pairs.
    Returns carries c1..ck where c_{i+1} = g_i + p_i g_{i-1} + ... + p_i..p_0 cin."""
    out = []
    for i in range(len(g)):
        terms = []
        for j in range(i, -1, -1):           # term g_j * p_{j+1..i}
            terms.append(nl.tree("and", [g[j]] + p[j + 1:i + 1]))
        terms.append(nl.tree("and", p[0:i + 1] + [cin]))
        out.append(nl.tree("or", terms))
    return out


def group_gp(nl, g, p):
    G = nl.tree("or", [nl.tree("and", [g[j]] + p[j + 1:]) for j in range(len(g))])
    P = nl.tree("and", p)
    return G, P


def chunk_size(n):
    """Largest power of 4 strictly smaller than n (integer arithmetic)."""
    size = 4
    while size * 4 < n:
        size *= 4
    return size


def cla_rec(nl, g, p, cin):
    """Hierarchical carry-lookahead with 4-wide lookahead units.
    Returns (carries into positions 1..n) i.e. list length n, last = cout."""
    n = len(g)
    if n <= 4:
        return lookahead_carries(nl, g, p, cin)
    size = chunk_size(n)                         # chunk size at this level
    chunks = [(i, min(i + size, n)) for i in range(0, n, size)]
    GP = [gp_rec(nl, g[a:b], p[a:b]) for a, b in chunks]
    chunk_c = lookahead_carries(nl, [x[0] for x in GP], [x[1] for x in GP], cin)
    carries = []
    cins = [cin] + chunk_c[:-1]
    for (a, b), ci, co in zip(chunks, cins, chunk_c):
        inner = cla_rec(nl, g[a:b], p[a:b], ci)
        carries += inner[:-1] + [co]             # chunk carry-out comes from upper level
    return carries


def gp_rec(nl, g, p):
    n = len(g)
    if n <= 4:
        return group_gp(nl, g, p)
    size = chunk_size(n)
    GP = [gp_rec(nl, g[i:i + size], p[i:i + size]) for i in range(0, n, size)]
    return group_gp(nl, [x[0] for x in GP], [x[1] for x in GP])


def cla(nl, A, B, cin):
    g = [nl.AND(a, b) for a, b in zip(A, B)]
    p = [nl.XOR(a, b) for a, b in zip(A, B)]
    c = cla_rec(nl, g, p, cin)
    cins = [cin] + c[:-1]
    S = [nl.XOR(pi, ci) for pi, ci in zip(p, cins)]
    return S, c[-1]


def csa_block_size(n):
    return max(1, round(math.sqrt(n)))


def csa(nl, A, B, cin):
    """Uniform carry-select: block size k = round(sqrt(n)).
    First block is a plain ripple adder; every later block computes ripple
    sums for carry-in 0 and 1 and selects with 2:1 multiplexers."""
    n, k = len(A), csa_block_size(len(A))
    S, c = ripple(nl, A[:k], B[:k], cin)
    for i in range(k, n, k):
        a, b = A[i:i + k], B[i:i + k]
        s0, c0 = ripple(nl, a, b, "0")
        s1, c1 = ripple(nl, a, b, "1")
        S += [nl.MUX(c, x0, x1) for x0, x1 in zip(s0, s1)]
        c = nl.MUX(c, c0, c1)
    return S, c


DESIGNS = {"rca": rca, "cla": cla, "csa": csa}


def emit(design, n):
    nl = Netlist()
    A = [f"a[{i}]" for i in range(n)]
    B = [f"b[{i}]" for i in range(n)]
    S, cout = DESIGNS[design](nl, A, B, "cin")
    sym = {"and": "&", "or": "|", "xor": "^"}
    lines = [f"module {design}{n}(input [{n-1}:0] a, input [{n-1}:0] b, input cin,",
             f"  output [{n-1}:0] s, output cout);"]
    for op, w, x, y in nl.gates:
        lines.append(f"  wire {w};")
    fix = lambda x: "1'b0" if x == "0" else "1'b1" if x == "1" else x
    for op, w, x, y in nl.gates:
        rhs = f"~{fix(x)}" if op == "not" else f"{fix(x)} {sym[op]} {fix(y)}"
        lines.append(f"  assign {w} = {rhs};")
    for i, s in enumerate(S):
        lines.append(f"  assign s[{i}] = {fix(s)};")
    lines.append(f"  assign cout = {fix(cout)};")
    lines.append("endmodule")
    return "\n".join(lines) + "\n", len(nl.gates)


if __name__ == "__main__":
    if len(sys.argv) == 4:
        d, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
        open(out, "w").write(emit(d, n)[0])
    else:
        import os
        os.makedirs("v", exist_ok=True)
        for d in ["rca", "cla", "csa"]:
            for n in [4, 8, 16, 32, 64]:
                open(f"v/{d}{n}.v", "w").write(emit(d, n)[0])
        print("Wrote 15 adders to the folder v/")
