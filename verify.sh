#!/bin/bash
# Checks that every adder gives the correct answer for ALL possible inputs.
# Yosys compares each circuit with the normal "a + b + cin" and uses a SAT solver to prove they are equal.
for d in rca cla csa; do
  for n in 4 8 16 32 64; do
    cat > v/ref$n.v <<V
module ref$n(input [$((n-1)):0] a, input [$((n-1)):0] b, input cin, output [$((n-1)):0] s, output cout);
  assign {cout, s} = a + b + cin;
endmodule
V
    if yosys -p "read_verilog v/$d$n.v v/ref$n.v; proc; flatten; miter -equiv -flatten -make_assert ref$n $d$n m; hierarchy -top m; sat -verify -prove-asserts m" 2>&1 | grep -q SUCCESS; then
      echo "$d$n: correct"
    else
      echo "$d$n: WRONG"
    fi
  done
done
