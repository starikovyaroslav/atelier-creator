import unittest,tempfile,struct,pathlib
from normalize_studio_weights import normalize
class NativeWeightTest(unittest.TestCase):
 def fixture(self):
  b=bytearray(1024);b[:4]=b'IDST'
  def w(o,n):struct.pack_into('<i',b,o,n)
  for o,n in [(4,10),(72,len(b)),(140,5),(204,1),(208,244),(244+64,1),(244+72,320),(320+80,2),(320+92,2),(320+104,500),(320+108,516)]:w(o,n)
  struct.pack_into('<I',b,136,0xc0000000)
  for o,weights in [(500,(174,61,19,0)),(508,(185,50,21,0)),(516,(100,100,55,0)),(524,(127,127,0,0))]:
   bones=(0,1,2,-1) if weights[2] else (0,1,-1,-1)
   struct.pack_into('<4B4b',b,o,*weights,*bones)
  return bytes(b)
 def test_exact_sum_and_idempotence(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'weighted.mdl';before=self.fixture();p.write_bytes(before);r=normalize(p);b=p.read_bytes();self.assertEqual(r['changedRows'],{'vertex':2,'normal':1});self.assertEqual(r['maxByteDelta'],1)
   for off in (500,508,516,524):self.assertEqual(sum(b[off:off+4]),255);self.assertEqual(b[off+4:off+8],before[off+4:off+8])
   self.assertEqual([i for i,(a,c) in enumerate(zip(before,b)) if a!=c],[500,508,524]);r2=normalize(p);self.assertEqual(r2['beforeSHA256'],r2['afterSHA256']);self.assertEqual(p.read_bytes(),b)
 def test_rejects_bad_sum(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'bad.mdl';b=bytearray(self.fixture());b[500]=100;p.write_bytes(b)
   with self.assertRaises(AssertionError):normalize(p)
   self.assertEqual(p.read_bytes(),b)
if __name__=='__main__':unittest.main()
