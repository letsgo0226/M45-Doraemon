import unittest
from core import encode,decode,checkpoint,recover
from certificate import verify
class Tests(unittest.TestCase):
    def test_bytes(self):
        for b in [b'',bytes(range(256))]+[bytes([x]) for x in range(256)]: self.assertEqual(decode(encode(b)),b)
    def test_invalid(self):
        with self.assertRaises(ValueError): decode(2)
    def test_recovery(self):
        s={'memory':['hello'],'tick':1}; c=checkpoint(s); d={'memory':[],'tick':1}; r=recover(c,d)
        self.assertEqual(r['after'],s); self.assertTrue(verify(c,d,r))
        r['after']['tick']=2; self.assertFalse(verify(c,d,r))
    def test_stop(self):
        self.assertEqual(recover('invalid',{},stop=True),{'status':'stopped'})
