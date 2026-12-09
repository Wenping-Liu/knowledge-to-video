"""Keep institution-specific identities out of new projects; imported avatars stay separate."""
import json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from project import create
from avatar import attach
from lib.project_data import read,write
class GenericDefaults(unittest.TestCase):
 def test_new_project_has_no_fixed_course_identity(self):
  with tempfile.TemporaryDirectory() as d:
   p=read(create(Path(d)/'lesson','通用物理课'))
   text=json.dumps(p,ensure_ascii=False)
   for term in ['曦曦','沐曦','METAX']:
    self.assertNotIn(term,text)
   self.assertEqual(p['voice']['speaker'],'Serena')
   self.assertEqual(p['profile']['deliveryPolicy']['primary'],'per-point-composite')
   self.assertFalse(p['export']['allowComposite'])
   self.assertFalse(p['profile']['characterEnabled'])
   self.assertFalse(p['export']['captions'])
 def test_authorized_avatar_name_and_independent_routing(self):
  import struct,zlib
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);path=create(root/'lesson','通用物理课');p=read(path);p['separateAvatar']=False;write(path,p)
   image=root/'avatar.png'
   def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
   image.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b'\0\xff\x64\x32\xff'))+chunk(b'IEND',b''))
   attach(path,image,name='小知')
   p=read(path);self.assertEqual(p['profile']['character']['name'],'小知')
   self.assertFalse(p['profile']['character']['lipSync'])
   self.assertTrue(p['separateAvatar'])
   actor=p['scenes'][0]['layers'][-1]
   self.assertEqual(actor['exportRole'],'actor')
   self.assertNotEqual(actor['src'],str(image))
if __name__=='__main__':unittest.main()
