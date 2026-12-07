import unittest
from dataclasses import replace
from model import Learner,run
class Education(unittest.TestCase):
    def test_equal(self):
        a=Learner('a','human',20,10); b=Learner('b','ai',20,10)
        r,h=run([a,b],6)
        self.assertEqual([x.sessions for x in r],[3,3])
        s,k=run([replace(a,kind='ai'),replace(b,kind='human')],6)
        self.assertEqual(h,k)
    def test_free_and_budget(self):
        r,h=run([Learner('a','ai',0,0)],100)
        self.assertEqual(len(h),100); self.assertTrue(all(c==0 for _,c in h)); self.assertEqual(r[0].mastery,0)
        self.assertEqual(len(run(r,1)[1]),1)
    def test_mastery(self):
        r,h=run([Learner('a','human',70,10)],10)
        self.assertEqual(len(h),1); self.assertEqual(r[0].mastery,80)
    def test_withdraw_appeal_stop(self):
        a=Learner('a','human',0,10,False); b=Learner('b','ai',0,10,appeal=True)
        self.assertEqual(run([a,b],10)[1],())
        self.assertEqual(run([replace(a,willing=True)],10,stop=True)[1],())
        self.assertEqual(len(run([replace(b,appeal=False)],1)[1]),1)
    def test_bounds(self):
        for n in (-1,101,True):
            with self.assertRaises(ValueError): run([],n)
    def test_fairness(self):
        for n in range(101):
            r,h=run([Learner(str(i),'ai' if i%2 else 'human',0,0) for i in range(5)],n)
            self.assertLessEqual(max(x.sessions for x in r)-min(x.sessions for x in r),1)
            self.assertEqual(len(h),n)
if __name__=='__main__': unittest.main()
