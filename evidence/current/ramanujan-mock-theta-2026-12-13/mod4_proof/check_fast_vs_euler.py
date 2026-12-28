import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fast_mod4 import c_mod4
from mock import psi0, psi1
N = 20000
a = c_mod4(N, 0); b = psi0(N)
print("psi0 mod 4: double-sum route == Eulerian form for m<=%d:" % N, all(int(a[m]) == b[m] % 4 for m in range(N + 1)))
a = c_mod4(N, 1); b = psi1(N)
print("psi1 mod 4: double-sum route == Eulerian form for m<=%d:" % N, all(int(a[m]) == b[m] % 4 for m in range(N + 1)))
