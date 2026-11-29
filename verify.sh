#!/bin/bash
# Formal equivalence: prove DUT == a+b+cin for ALL inputs (SAT-based miter).
d=$1; n=$2
cat > v/ref$n.v <<V
module ref$n(input [$((n-1)):0] a, input [$((n-1)):0] b, input cin, output [$((n-1)):0] s, output cout);
  assign {cout, s} = a + b + cin;
endmodule
V
yosys -p "read_verilog v/$d$n.v v/ref$n.v; proc; flatten; miter -equiv -flatten -make_assert ref$n $d$n m; hierarchy -top m; sat -verify -prove-asserts m" 2>&1 | grep -E "SUCCESS|FAIL|ERROR" | head -1
