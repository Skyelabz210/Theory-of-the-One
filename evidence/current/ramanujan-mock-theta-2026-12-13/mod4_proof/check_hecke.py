import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qseries import mul, theta4, neg_q, sub
from mock import psi0, psi1
from hecke import S0, S1
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
t4 = theta4(N)
a = mul(t4, psi0(N)); b = S0(N)
print("theta4*psi0 == -S0 :", all(x == -y for x, y in zip(a, b)), "to q^%d" % N)
a = mul(t4, psi1(N)); b = S1(N)
print("theta4*psi1 ==  S1 :", all(x == y for x, y in zip(a, b)), "to q^%d" % N)
