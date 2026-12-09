"""Audio-driven component timing must follow the same anchors in Python and the browser."""
import copy,json,subprocess,sys,unittest,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from lib.teaching_timing import retime_scene
from lib.timeline import subtitle_text
class ComponentTiming(unittest.TestCase):
 def fixture(self):
  return {'id':'s01','narration':'保存结果。停止实例。','leadIn':.2,'duration':5,'audio':{'sha256':'a','cues':[{'start':0,'end':1,'text':'保存结果。'},{'start':2,'end':4,'text':'停止实例。'}]},'beats':[{'id':'save','speech':'保存结果。'},{'id':'stop','speech':'停止实例。'}],'layers':[{'id':'world','component':'lessonWorld','keyframes':[],'events':{},'eventBeats':{'save':['save','save'],'stop':['stop','stop']},'componentActions':[{'event':'save','change':'文件进入文件夹','start':0,'end':1}]}]}
 def test_actions_follow_real_replaced_audio(self):
  s=self.fixture();retime_scene(s);self.assertEqual(s['layers'][0]['events']['stop'],[2.2,4.2]);s['audio']['sha256']='b';s['audio']['cues'][1].update(start=2.6,end=4.5);retime_scene(s);self.assertEqual(s['layers'][0]['events']['stop'],[2.8,4.7]);self.assertEqual(s['layers'][0]['componentActions'][0]['start'],.2)
 def test_browser_and_export_anchor_math_agree(self):
  if not shutil.which('node'):self.skipTest('node unavailable')
  s=self.fixture();expected=copy.deepcopy(s);retime_scene(expected);js='global.window={};'+(ROOT/'assets/editor-template/renderer.js').read_text()+"const s=JSON.parse(require('fs').readFileSync(0,'utf8'));window.KTVRenderer.retimeScene(s);process.stdout.write(JSON.stringify(s));";actual=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(s).encode()));self.assertEqual(actual,expected)
 def test_display_punctuation_does_not_mutate_spoken_script(self):
  source='先保存结果，再停止实例。';self.assertEqual(subtitle_text(source),'先保存结果再停止实例');self.assertEqual(source,'先保存结果，再停止实例。')
if __name__=='__main__':unittest.main()
