"""Apply AI-authored scenes to a new project, retaining the bundled actor and composition."""
import argparse,copy,json
from pathlib import Path
from lib.project_data import read,write
from lib.default_assets import attach
from package import build_html

def apply(path,storyboard):
    path=Path(path).resolve();p=read(path);story=read(storyboard)
    scenes=story.get('scenes',[])
    if not scenes or len({s.get('id') for s in scenes})!=len(scenes):raise ValueError('分镜须非空且id唯一')
    for s in scenes:
        if not s.get('id') or not s.get('title') or not s.get('narration') or not s.get('layers') or not s.get('beats'):raise ValueError('每镜须有id title narration layers beats')
        s.setdefault('leadIn',p['profile']['leadIn']);s.setdefault('gapAfter',p['profile']['gapAfter']);s.setdefault('duration',8)
        s['audio']=None;s.pop('timing',None)
    reusable=copy.deepcopy([l for l in p['scenes'][0]['layers'] if l.get('exportRole') in ['actor','mouth','background-opening','background','background-closing']])
    p['scenes']=copy.deepcopy(scenes)
    for scene in p['scenes']:
        roles={l.get('exportRole') for l in scene['layers']}
        scene['layers'] += [copy.deepcopy(l) for l in reusable if l.get('exportRole') not in roles]
    for key in ['teaching','sources','coverage']:
        if key in story:p[key]=story[key]
    p.pop('prebuiltComposite',None);p['revision']=p.get('revision',0)+1
    if p['profile'].get('defaultAssets'):attach(p,path.parent)
    write(path,p);build_html(path);return path
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project',required=True);ap.add_argument('--storyboard',required=True);a=ap.parse_args();print(apply(a.project,a.storyboard))
