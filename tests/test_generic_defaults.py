"""Default production assets are portable; neutral opt-out and avatar replacement remain explicit."""
import hashlib,json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from project import create
from avatar import attach
from lib.project_data import read,write,validate,bytes_for
from storyboard import apply
class DefaultAssets(unittest.TestCase):
 def test_new_topic_has_assets_and_no_old_speech(self):
  with tempfile.TemporaryDirectory() as d:
   path=create(Path(d)/'lesson','缓存的作用');p=read(path)
   self.assertEqual(p['voice']['speaker'],'Serena');self.assertTrue(p['export']['allowComposite']);self.assertEqual(p['export']['mode'],'composite');self.assertTrue(p['profile']['characterEnabled'])
   self.assertEqual(p['assembly']['title'],'缓存的作用');self.assertEqual(read(path.parent/'runtime.settings.json'),{})
   for scene in p['scenes']:
    self.assertIsNone(scene['audio']);roles={l.get('exportRole') for l in scene['layers']};self.assertTrue({'actor','mouth','background-opening','background','background-closing'}<=roles)
    actor=next(l for l in scene['layers'] if l.get('exportRole')=='actor');self.assertGreater(len(actor['frames']),20)
    self.assertEqual(len([l for l in scene['layers'] if l.get('exportRole')=='mouth']),5)
   manifest=read(ROOT/'assets/defaults/manifest.json')
   for f in manifest['files']:self.assertEqual(hashlib.sha256((path.parent/'图片/默认'/f['path']).read_bytes()).hexdigest(),f['sha256'])
   self.assertFalse(validate(p,path.parent,False))
 def test_explicit_neutral_profile_does_not_attach_brand(self):
  with tempfile.TemporaryDirectory() as d:
   p=read(create(Path(d)/'lesson','电流',ROOT/'assets/profiles/generic-midcentury-serena.json'))
   self.assertNotIn('assembly',p);self.assertFalse(p['export']['allowComposite']);self.assertFalse(any(l.get('exportRole')=='actor' for s in p['scenes'] for l in s['layers']))
 def test_new_story_replaces_content_but_keeps_independent_tracks(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);path=create(root/'lesson','缓存');story=root/'story.json'
   scenes=[{'id':str(i),'title':'新知识','narration':'缓存保存结果。','layers':[{'id':'label','type':'text','text':'新标签'}],'beats':[{'id':'b','speech':'缓存保存结果。','layerIds':['label']}]} for i in range(3)]
   write(story,{'scenes':scenes});apply(path,story);p=read(path)
   self.assertEqual([x['sceneId'] for x in p['assembly']['camera']['cuts']],['1','2'])
   for s in p['scenes']:self.assertEqual(s['narration'],'缓存保存结果。');self.assertTrue(any(l.get('exportRole')=='actor' for l in s['layers']))
 def test_replacement_drops_old_actor_and_old_mouth(self):
  import struct,zlib
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);path=create(root/'lesson','缓存');image=root/'avatar.png'
   def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
   image.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b'\0\xff\x64\x32\xff'))+chunk(b'IEND',b''))
   attach(path,image,name='小知');p=read(path)
   self.assertEqual(p['profile']['character']['name'],'小知')
   self.assertEqual(len([l for l in p['scenes'][0]['layers'] if l.get('exportRole')=='actor']),1)
   self.assertFalse(any(l.get('exportRole')=='mouth' for l in p['scenes'][0]['layers']))
if __name__=='__main__':unittest.main()
