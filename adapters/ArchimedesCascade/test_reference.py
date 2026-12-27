import unittest
from fractions import Fraction

import reference as R


class AdapterReferenceTests(unittest.TestCase):
    def test_gmi_and_composite_crt(self):
        self.assertEqual(R.generalized_inverse(6, 10, 2), (2, 5, 2))
        self.assertEqual(R.merge_congruences((1, 4), (3, 6)), (9, 12))
        with self.assertRaises(R.NoSolution):
            R.generalized_inverse(6, 10, 3)

    def test_published_multiplier(self):
        self.assertEqual(R.universal_multipliers(17, 5)[1:], [1, -44, -32, -5056, -227266])
        self.assertEqual(R.binomial_multipliers(17, 5), R.universal_multipliers(17, 5))

    def test_mock_theta_line(self):
        f = [1, 1, -2, 3, -3, 3, -5, 7, -6, 6, -10]
        self.assertEqual(R.cascade_coordinates(Fraction(1, 2), f, 10),
                         [1, -1, -24, -849, -35539, -1633971, -79756307,
                          -4057904499, -212846773302, -11427690712331, -624958081472258])

    def test_transfer_group_and_inverse(self):
        d = 8
        a = R.transfer_matrix(2, d)
        b = R.transfer_matrix(3, d)
        c = R.transfer_matrix(5, d)
        self.assertEqual(R._matmul(a, b), c)
        identity = [[int(i == j) for j in range(d)] for i in range(d)]
        self.assertEqual(R._matmul(R.inverse_basis_matrix(9, d), R.basis_matrix(9, d)), identity)


if __name__ == "__main__":
    unittest.main(verbosity=2)
