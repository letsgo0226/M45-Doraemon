import unittest
from itertools import product
from fractions import Fraction
from model import optimize, simulate

class Safety(unittest.TestCase):
    def test_exhaustive(self):
        for state in product(range(11),repeat=3):
            for budget in range(7):
                for weight in (0,Fraction(1,2),1):
                    r=optimize(state,budget,weight)
                    self.assertLessEqual(sum(r["allocation"]),budget)
                    self.assertTrue(all(x<=y<=10 for x,y in zip(state,r["after"])))
                    feasible=[tuple(x+y for x,y in zip(state,a)) for a in product(range(3),repeat=3) if sum(a)<=budget and all(x+y<=10 for x,y in zip(state,a))]
                    score=lambda e:(min(e[:2]),e[0]+e[1]+weight*e[2])
                    self.assertEqual(score(r["after"]),max(map(score,feasible)))
    def test_stop(self):
        self.assertIsNone(optimize((1,2,3),3,stop=True))
        self.assertTrue(all(not x["history"] for x in simulate(stop=True)))
    def test_bounds(self):
        for n in (-1,11,True):
            with self.assertRaises(ValueError): simulate(n)
        with self.assertRaises(ValueError): optimize((1,2,3),7)
    def test_deterministic(self):
        self.assertEqual(simulate(),simulate())
if __name__=="__main__": unittest.main()
