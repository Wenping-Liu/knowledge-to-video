"""Regression: an interior zero codec ID must never cut speech from the end."""
import sys,unittest
from pathlib import Path
from types import SimpleNamespace
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from voice import mlx_complete_generation

class FakeMx:
 int32=np.int32
 any=staticmethod(np.any)
 array=staticmethod(np.array)
 @staticmethod
 def eval(*values):pass

class TailTests(unittest.TestCase):
 def engine(self,codes,fail=False):
  def bad_decode(c):
   # IDs 1, 0, 2 represent three real frames, not a padded two-frame clip.
   return np.arange(c.shape[1]*8,dtype=np.float32)[None,:],np.array([(c[...,0]>0).sum()*8])
  e=SimpleNamespace(speech_tokenizer=SimpleNamespace(decode=bad_decode))
  def generate(**kwargs):
   wave,length=e.speech_tokenizer.decode(codes)
   if fail:raise RuntimeError('generation failed')
   yield wave[0,:length[0]]
  e.generate_custom_voice=generate
  return e,bad_decode
 def test_preserves_interior_zero_and_last_frame(self):
  codes=np.array([[[1,2],[0,3],[2,4]]]);e,original=self.engine(codes)
  old=next(e.generate_custom_voice());self.assertEqual(len(old),16)
  result,checks=mlx_complete_generation(e,FakeMx)
  self.assertEqual(len(result[0]),24);self.assertEqual(result[0][-1],23)
  self.assertEqual(checks[0]['restoredSamples'],8);self.assertEqual(checks[0]['zeroCodecIds'],1)
  self.assertIs(e.speech_tokenizer.decode,original)
 def test_already_complete_decoder_is_unchanged(self):
  codes=np.array([[[1,2],[2,3]]]);e,original=self.engine(codes)
  result,checks=mlx_complete_generation(e,FakeMx)
  self.assertEqual(len(result[0]),16);self.assertEqual(checks[0]['restoredSamples'],0)
  self.assertIs(e.speech_tokenizer.decode,original)
 def test_restores_decoder_on_failure(self):
  e,original=self.engine(np.array([[[1,2],[0,3],[2,4]]]),True)
  with self.assertRaisesRegex(RuntimeError,'generation failed'):mlx_complete_generation(e,FakeMx)
  self.assertIs(e.speech_tokenizer.decode,original)
 def test_rejects_padded_input(self):
  e,original=self.engine(np.array([[[1,2],[-1,-1]]]))
  with self.assertRaises(ValueError):mlx_complete_generation(e,FakeMx)
  self.assertIs(e.speech_tokenizer.decode,original)

if __name__=='__main__':unittest.main()
