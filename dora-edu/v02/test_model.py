import unittest
from itertools import product
from model import allocate,audit,teach,Learner
class Tests(unittest.TestCase):
    def test_incentives(self):
        self.assertEqual(audit('universal'),(0,None,270))
        self.assertGreater(audit('remedial')[0],0)
    def test_fair(self):
        for r in product(range(3),repeat=2):
            for b in range(5):
                a=allocate(r,b,'universal'); self.assertEqual(sum(a),b); self.assertLessEqual(abs(a[0]-a[1]),1)
    def test_adaptive(self):
        self.assertEqual(teach(Learner('ai',0,0,(0,1)),3),(2,((0,0,0),(1,1,0),(1,1,0))))
    def test_lifelong(self):
        self.assertEqual(teach(Learner('human',2,2,(1,1)),2)[0],4)
    def test_stop(self):
        self.assertEqual(teach(Learner('ai',0,0,(1,1)),4,True),(0,()))
        self.assertEqual(teach(Learner('human',0,0,(1,1),False),4),(0,()))
    def test_no_convergence(self):
        self.assertEqual(teach(Learner('ai',0,0,(0,0)),4)[0],0)
    def test_bounds(self):
        with self.assertRaises(ValueError): allocate((0,0),5,'universal')
        with self.assertRaises(ValueError): teach(Learner('ai',0,0,(1,1)),5)
