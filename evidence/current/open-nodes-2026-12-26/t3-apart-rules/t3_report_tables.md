# Node T3 at the 4,000,000 window: report tables (written from t3_cells_4M.csv)

## T1 cells in full (every law of the family has at least 12 terms; 59 cells)

| l | family | K_min | rule predicts | observed | status | why the rule says so (preregistered) |
|---|---|---|---|---|---|---|
| 349 | A | 33 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 353 | A | 32 | apart | apart | PASS | l = 15^2 + 2*8^2, 5 divides x |
| 367 | A | 30 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 379 | A | 28 | together | together | PASS | l = 19^2 + 2*3^2, 5 divides neither x nor y |
| 383 | A | 28 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 389 | A | 27 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 419 | A | 23 | together | together | PASS | l = 9^2 + 2*13^2, 5 divides neither x nor y |
| 421 | A | 23 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 433 | A | 22 | together | together | PASS | l = 19^2 + 2*6^2, 5 divides neither x nor y |
| 457 | A | 19 | together | together | PASS | l = 13^2 + 2*12^2, 5 divides neither x nor y |
| 461 | A | 19 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 463 | A | 19 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 487 | A | 17 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 491 | A | 17 | apart | apart | PASS | l = 21^2 + 2*5^2, 5 divides y |
| 499 | A | 16 | apart | apart | PASS | l = 7^2 + 2*15^2, 5 divides y |
| 503 | A | 16 | apart | apart | PASS | (-2/l) = -1: l = 7 mod 8, so l is not x^2 + 2y^2 |
| 509 | A | 16 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 541 | A | 14 | apart | apart | PASS | (-2/l) = -1: l = 5 mod 8, so l is not x^2 + 2y^2 |
| 571 | A | 13 | apart | apart | PASS | l = 11^2 + 2*15^2, 5 divides y |
| 577 | A | 12 | together | together | PASS | l = 17^2 + 2*12^2, 5 divides neither x nor y |
| 593 | A | 12 | together | together | PASS | l = 9^2 + 2*16^2, 5 divides neither x nor y |
| 347 | B | 33 | apart | apart | PASS | l = 2 mod 3 |
| 353 | B | 32 | apart | apart | PASS | l = 2 mod 3 |
| 367 | B | 30 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(4) + 12*(4)^2 |
| 373 | B | 29 | together | together | PASS | l = 7*(-5)^2 + 6*(-5)*(-3) + 12*(-3)^2 |
| 383 | B | 27 | apart | apart | PASS | l = 2 mod 3 |
| 397 | B | 25 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(-1) + 12*(-1)^2 |
| 433 | B | 21 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(5) + 12*(5)^2 |
| 443 | B | 20 | apart | apart | PASS | l = 2 mod 3 |
| 457 | B | 19 | apart | apart | PASS | l = 3*12^2 + 25*1^2 |
| 463 | B | 19 | apart | apart | PASS | l = 3*11^2 + 25*2^2 |
| 467 | B | 18 | apart | apart | PASS | l = 2 mod 3 |
| 487 | B | 17 | together | together | PASS | l = 7*(-5)^2 + 6*(-5)*(-4) + 12*(-4)^2 |
| 503 | B | 16 | apart | apart | PASS | l = 2 mod 3 |
| 523 | B | 14 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(6) + 12*(6)^2 |
| 547 | B | 13 | apart | apart | PASS | l = 3*7^2 + 25*4^2 |
| 557 | B | 13 | apart | apart | PASS | l = 2 mod 3 |
| 563 | B | 12 | apart | apart | PASS | l = 2 mod 3 |
| 577 | B | 12 | together | together | PASS | l = 7*(-7)^2 + 6*(-7)*(-3) + 12*(-3)^2 |
| 347 | G | 33 | apart | apart | PASS | l = 3 mod 4 |
| 349 | G | 32 | together | together | PASS | l = 1 mod 4 |
| 353 | G | 32 | together | together | PASS | l = 1 mod 4 |
| 359 | G | 31 | apart | apart | PASS | l = 3 mod 4 |
| 379 | G | 27 | apart | apart | PASS | l = 3 mod 4 |
| 397 | G | 25 | together | together | PASS | l = 1 mod 4 |
| 409 | G | 24 | together | together | PASS | l = 1 mod 4 |
| 431 | G | 21 | apart | apart | PASS | l = 3 mod 4 |
| 433 | G | 21 | together | together | PASS | l = 1 mod 4 |
| 443 | G | 20 | apart | apart | PASS | l = 3 mod 4 |
| 461 | G | 18 | together | together | PASS | l = 1 mod 4 |
| 463 | G | 18 | apart | apart | PASS | l = 3 mod 4 |
| 487 | G | 16 | apart | apart | PASS | l = 3 mod 4 |
| 491 | G | 16 | apart | apart | PASS | l = 3 mod 4 |
| 499 | G | 16 | apart | apart | PASS | l = 3 mod 4 |
| 509 | G | 15 | together | together | PASS | l = 1 mod 4 |
| 521 | G | 14 | together | together | PASS | l = 1 mod 4 |
| 547 | G | 13 | apart | apart | PASS | l = 3 mod 4 |
| 571 | G | 12 | apart | apart | PASS | l = 3 mod 4 |
| 577 | G | 12 | together | together | PASS | l = 1 mod 4 |

## T2 cells (K_min from 2 to 11), primes by class

- family A, rule predicts apart, observed apart, status PASS: 57 cells: 607, 617, 619, 647, 661, 673, 701, 709, 727, 739, 743, 811, 821, 823, 829, 863, 887, 941, 967, 983, 1021, 1061, 1063, 1069, 1087, 1103, 1109, 1181, 1193, 1223, 1229, 1259, 1291, 1297, 1301, 1303, 1327, 1367, 1381, 1423, 1429, 1447, 1487, 1543, 1549, 1567, 1571, 1583, 1607, 1621, 1663, 1669, 1709, 1741, 1777, 1783, 1789
- family A, rule predicts together, observed together, status PASS: 28 cells: 659, 691, 857, 859, 937, 953, 971, 977, 1019, 1033, 1051, 1091, 1097, 1153, 1171, 1217, 1433, 1451, 1459, 1499, 1531, 1553, 1579, 1619, 1657, 1697, 1699, 1753
- family B, rule predicts apart, observed apart, status PASS: 49 cells: 587, 593, 607, 613, 617, 643, 647, 653, 673, 677, 683, 733, 743, 773, 797, 827, 857, 863, 887, 907, 947, 953, 967, 977, 983, 997, 1013, 1097, 1103, 1163, 1187, 1193, 1213, 1217, 1223, 1237, 1277, 1283, 1307, 1367, 1373, 1423, 1427, 1433, 1483, 1487, 1493, 1523, 1553
- family B, rule predicts together, observed together, status PASS: 21 cells: 727, 757, 787, 823, 853, 877, 883, 937, 1033, 1063, 1087, 1093, 1117, 1123, 1153, 1297, 1303, 1327, 1447, 1453, 1543
- family G, rule predicts apart, observed apart, status PASS: 32 cells: 599, 631, 659, 683, 739, 743, 751, 823, 827, 863, 883, 907, 911, 919, 947, 967, 991, 1019, 1031, 1051, 1087, 1103, 1163, 1171, 1187, 1283, 1303, 1327, 1367, 1423, 1439, 1451
- family G, rule predicts together, observed together, status PASS: 34 cells: 593, 601, 661, 677, 733, 761, 769, 773, 797, 829, 853, 857, 881, 929, 937, 941, 997, 1013, 1021, 1049, 1069, 1097, 1109, 1153, 1181, 1193, 1217, 1237, 1249, 1277, 1301, 1321, 1361, 1433

## T3 cells (K_min = 1, one term; weak form), primes by class

- family A, rule predicts apart, observed apart, status PASS: 100 cells: 1823, 1847, 1861, 1873, 1901, 1949, 1979, 2029, 2063, 2069, 2087, 2131, 2141, 2143, 2153, 2207, 2221, 2269, 2273, 2287, 2309, 2339, 2341, 2377, 2381, 2383, 2389, 2417, 2423, 2447, 2459, 2503, 2531, 2543, 2549, 2617, 2621, 2647, 2659, 2663, 2687, 2741, 2749, 2767, 2789, 2851, 2861, 2887, 2903, 2909, 2927, 3023, 3061, 3109, 3167, 3181, 3217, 3221, 3229, 3259, 3299, 3301, 3313, 3343, 3389, 3407, 3461, 3463, 3469, 3527, 3539, 3541, 3581, 3583, 3593, 3607, 3623, 3673, 3701, 3709, 3727, 3767, 3821, 3823, 3847, 3851, 3863, 3931, 3943, 3967, 3989, 4007, 4019, 4021, 4051, 4073, 4099, 4127, 4153, 4177
- family A, rule predicts together, observed mixed, status PASS: 57 cells: 1811, 1913, 1931, 1993, 2011, 2017, 2099, 2113, 2137, 2179, 2251, 2297, 2371, 2393, 2411, 2473, 2539, 2579, 2593, 2633, 2657, 2699, 2713, 2731, 2753, 2777, 2819, 2833, 2857, 2897, 2939, 2953, 2971, 3011, 3019, 3137, 3251, 3257, 3331, 3371, 3433, 3457, 3491, 3499, 3571, 3617, 3659, 3691, 3697, 3739, 3779, 3793, 3833, 4057, 4091, 4139, 4211
- family B, rule predicts apart, observed apart, status PASS: 47 cells: 1583, 1597, 1607, 1613, 1627, 1637, 1657, 1667, 1697, 1723, 1733, 1747, 1753, 1787, 1823, 1847, 1877, 1907, 1913, 1973, 1987, 1993, 1997, 2003, 2027, 2053, 2063, 2087, 2153, 2207, 2213, 2237, 2243, 2267, 2273, 2287, 2297, 2333, 2357, 2377, 2393, 2417, 2423, 2447, 2467, 2477, 2503
- family B, rule predicts together, observed together, status PASS: 19 cells: 1567, 1663, 1693, 1777, 1783, 1867, 1873, 1933, 2017, 2083, 2113, 2137, 2143, 2203, 2293, 2347, 2383, 2437, 2473
- family G, rule predicts apart, observed apart, status PASS: 23 cells: 1471, 1499, 1523, 1579, 1583, 1607, 1619, 1663, 1667, 1723, 1747, 1759, 1787, 1831, 1871, 1999, 2003, 2011, 2027, 2039, 2083, 2087, 2111
- family G, rule predicts together, observed together, status PASS: 22 cells: 1489, 1553, 1601, 1609, 1613, 1637, 1657, 1669, 1693, 1697, 1721, 1741, 1753, 1777, 1861, 1889, 1949, 1973, 1993, 2029, 2089, 2113

