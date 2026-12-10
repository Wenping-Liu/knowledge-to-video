"""Attach bundled production assets without copying any old narration or teaching content."""
import copy,json,shutil
from pathlib import Path

SKILL=Path(__file__).resolve().parents[2]
def attach(project,root):
    root=Path(root);source=SKILL/'assets/defaults'
    manifest=json.loads((source/'manifest.json').read_text(encoding='utf-8'))
    target=root/'图片/默认';shutil.copytree(source,target,dirs_exist_ok=True)
    template=copy.deepcopy(manifest['layers'])
    if project.get('profile',{}).get('characterEnabled') is False or project.get('profile',{}).get('character',{}).get('name','曦曦')!='曦曦':
        template=[l for l in template if l.get('exportRole') not in ['actor','mouth']]
    for layer in template:
        for owner in layer.get('frames',[]) if layer['type']=='clip' else [layer]:
            owner['src']='图片/默认/'+owner['src']
    for scene in project['scenes']:
        roles={l.get('exportRole') for l in scene['layers']}
        scene['layers'] += [copy.deepcopy(l) for l in template if l.get('exportRole') not in roles]
    project['avatarCanvas']=copy.deepcopy(manifest['avatarCanvas'])
    previous=copy.deepcopy(project.get('assembly',{}));project['assembly']=copy.deepcopy(manifest['assembly']);project['assembly'].update(previous)
    if not project['assembly'].get('title'):project['assembly']['title']=project['title']
    scenes=project['scenes']
    existing=project['assembly'].get('camera',{}).get('cuts',[]);ids={s['id'] for s in scenes}
    if len(scenes)>1 and (not existing or any(c.get('sceneId') not in ids for c in existing)):
        cuts=[{'sceneId':scenes[1]['id'],'boundary':'sceneStart','offset':0,'layout':'focus','seconds':.65}]
        if len(scenes)>2:cuts.append({'sceneId':scenes[-1]['id'],'boundary':'sceneStart','offset':0,'layout':'dual','seconds':.65})
        project['assembly']['camera']['cuts']=cuts
    project['export']={**project.get('export',{}),'mode':'composite','captions':True,'allowComposite':True}
    project['separateAvatar']=True
    return project
