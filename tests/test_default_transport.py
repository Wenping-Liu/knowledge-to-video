import copy,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from lib.project_data import compact_embedded,expand_embedded,read,write
class SharedMediaTransport(unittest.TestCase):
 def test_repeated_actor_frames_are_stored_once_and_restore(self):
  src='data:image/png;base64,YWJj';p={'scenes':[{'layers':[{'type':'image','src':src},{'type':'clip','frames':[{'src':src}]}]} for i in range(14)]}
  q=compact_embedded(p);self.assertEqual(len(q['embeddedAssets']),1);self.assertEqual(expand_embedded(q),p)
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'p.json';write(f,q);self.assertEqual(read(f),p)
 def test_missing_asset_index_fails_instead_of_silently_rendering(self):
  with self.assertRaises(ValueError):expand_embedded({'scenes':[{'layers':[{'type':'image','src':'asset://missing'}]}],'embeddedAssets':{}})
