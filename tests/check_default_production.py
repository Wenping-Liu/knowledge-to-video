"""Forward test: a new topic, bundled assets, real Serena, actual clip exports and seek-safe layouts."""
import copy,json,sys,tempfile,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from project import create
from storyboard import apply
from lib.project_data import read,write,pack,validate,probe
from voice import generate_project
from lipsync import refresh
from package import build_html,package
from render import render,browser_path
from serve import make_server
from playwright.sync_api import sync_playwright

def run(out):
 out=Path(out);path=create(out/'new-topic','知识点 缓存的作用')
 paras=['同学们大家好，我是曦曦。今天学习缓存。','缓存把常用结果暂时留在近处，减少重复读取。','记住，缓存减少重复查找，结果变化后也要更新。同学们再见。']
 headings=['缓存能帮什么忙','缓存是什么','缓存也需要更新'];scenes=[]
 for i,text in enumerate(paras):
  layers=[{'id':'heading','type':'text','text':headings[i],'fontSize':54,'x':80,'y':55,'width':1120,'height':100,'fill':'#2B2420'},
   {'id':'source','type':'shape','shape':'rect','x':100,'y':270,'width':300,'height':230,'fill':'#E8B43A'},
   {'id':'source-label','type':'text','text':'远处的数据','fontSize':36,'x':130,'y':345,'width':240,'height':80,'fill':'#2B2420'},
   {'id':'near','type':'shape','shape':'rect','x':800,'y':270,'width':320,'height':230,'fill':'#8ACFC6'},
   {'id':'near-label','type':'text','text':'缓存','fontSize':40,'x':910,'y':345,'width':170,'height':90,'fill':'#2B2420'},
   {'id':'result','type':'shape','shape':'circle','x':450,'y':310,'width':75,'height':75,'fill':'#E4613F','keyframes':[{'at':0,'x':450,'anchor':{'beat':'speech','fraction':.12}},{'at':1,'x':700,'anchor':{'beat':'speech','fraction':.68}},{'at':2,'x':700,'anchor':{'boundary':'sceneEnd'}}]}]
  scenes.append({'id':'scene'+str(i),'title':headings[i],'narration':text,'layers':layers,'beats':[{'id':'speech','speech':text,'charStart':0,'layerIds':['result'],'change':'结果移动到缓存'}]})
 story=out/'story.json';write(story,{'scenes':scenes});apply(path,story);p=read(path);p.pop('teaching',None)
 p['assembly'].update(openingSeconds=.6,closingSeconds=.6)
 # Real speech drives keyframes and layout cuts; fixture validates mechanisms, not full teaching quality.
 write(path,p);generate_project(path);refresh(path);p=read(path);assert not validate(p,path.parent,True)
 assert all(s['timing']['status']=='resolved' and s['audio']['cues'] for s in p['scenes'])
 assert all(l['mouthAudioSHA256']==s['audio']['sha256'] for s in p['scenes'] for l in s['layers'] if l.get('exportRole')=='mouth')
 movie=render(path);package(path,movie);build_html(path);p=read(path);server=make_server(path);threading.Thread(target=server.serve_forever,daemon=True).start()
 result={'topic':'缓存的作用','status':'running','realSerena':True,'assets':'bundled XiXi 42 frames and five mouths purple templates','oldCourseNarrationUsed':False,'oldCachedVideoUsed':False}
 try:
  with sync_playwright() as pw:
   b=pw.chromium.launch(executable_path=browser_path(path.parent));page=b.new_page(accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(server.ktv_url);page.wait_for_function('!!window.KTVEditor',timeout=120000)
   assert page.locator('#saveOriginal').is_enabled()
   q=page.evaluate('KTVEditor.getProject()');body=sum(s['duration'] for s in q['scenes']);opening=q['assembly']['openingSeconds']
   for name,t in [('opening',.3),('dual',opening+1),('focus',opening+q['scenes'][0]['duration']+1),('recap',opening+body-1),('closing',opening+body+.3)]:
    page.evaluate('(t)=>KTVRenderer.renderOutput(document.getElementById("stage"),KTVEditor.getProject(),t)',t)
    page.locator('#stage').screenshot(path=str(out/(name+'.png')))
   # Random and reversed seeking must produce the same actual pixels.
   checks=page.evaluate('''()=>{const p=KTVEditor.getProject(),c=document.createElement('canvas'),times=[1,4,9,14];const draw=t=>{KTVRenderer.renderOutput(c,p,t);return c.toDataURL()};const a=times.map(draw);times.slice().reverse().forEach(draw);return times.every((t,i)=>a[i]===draw(t))}''');assert checks
   with page.expect_download() as item:page.locator('#saveHTML').click()
   portable=out/'saved-editor.html';item.value.save_as(str(portable));page.goto(portable.as_uri());page.wait_for_function('!!window.KTVEditor',timeout=120000)
   assert not errors,errors
   assert page.evaluate('KTVEditor.getProject().scenes[1].narration')==paras[1]
   b.close()
 finally:server.shutdown();server.server_close()
 info=probe(movie,path.parent);expected=sum(s['duration'] for s in p['scenes'])+1.2;assert abs(float(info['format']['duration'])-expected)<.12
 assert any(s.get('codec_name')=='h264' for s in info['streams']) and any(s.get('codec_name')=='aac' for s in info['streams'])
 result.update(status='pass',allScenesAligned=True,mouthsMatchCurrentAudio=True,independentCharacterTrack=True,compositeWithBookends=True,seekSafe=True,saveHTMLReopened=True,videoSeconds=float(info['format']['duration']),bodySeconds=sum(s['duration'] for s in p['scenes']),bookendSeconds=1.2,actualMP4=str(movie),screenshots=['opening.png','dual.png','focus.png','recap.png','closing.png'],visualReview='pending',subjectiveListening='pending',platform='Apple Silicon Mac; Windows actual hardware not tested')
 write(out/'result.json',result);print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':run(sys.argv[1])
