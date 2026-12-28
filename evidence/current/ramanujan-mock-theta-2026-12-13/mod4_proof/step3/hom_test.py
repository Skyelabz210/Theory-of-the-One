import sys
sys.argv = ['x']
exec(open('ray_character.py').read().split("def cone_residues")[0])
S = [b for b in G if nrm(b) % 60 == 1]
g = {b: F0(mul((3, 1), b)) for b in S}
one = (1, 0); c = g[one]
bad = sum(1 for x in S for y in S if g[mul(x, y)] * c != g[x] * g[y])
print("|S| =", len(S), " g(1) =", c, " pairs breaking g(xy) g(1) = g(x) g(y):", bad, "of", len(S)**2)
# try modulus 120 instead
