"""Refresh existing cartoon mouth sprite layers from current valid audio; keeps imported art local."""
import argparse,array,math,subprocess
from pathlib import Path
from lib.project_data import read,write,audio_valid,bytes_for,tool

def refresh(path):
    path=Path(path).resolve();p=read(path);count=0
    for s in p['scenes']:
        mouths=[l for l in s['layers'] if l.get('exportRole')=='mouth']
        if not mouths:continue
        if not audio_valid(s,p):raise ValueError(s['id']+'请先更新当前配音')
        raw=subprocess.check_output([tool('ffmpeg',path.parent),'-v','error','-i','pipe:0','-ar','24000','-ac','1','-f','s16le','-'],input=bytes_for(path.parent,s['audio']['src']))
        samples=array.array('h');samples.frombytes(raw)
        if __import__('sys').byteorder!='little':samples.byteswap()
        keys=[];units=s['audio'].get('alignment',{}).get('units',[])
        for i in range(math.ceil(s['audio']['duration']*25)+1):
            t=i/25;q=samples[max(0,int((t-.02)*24000)):int((t+.02)*24000)]
            rms=math.sqrt(sum(v*v for v in q)/max(1,len(q)))/32768
            active=not units or any(u['start']<=t<u['end'] for u in units)
            keys.append(0 if not active or rms<.008 else min(len(mouths)-1,max(1,round(rms*32))))
        for l in mouths:l.update(mouthKeys=keys,mouthAudioSHA256=s['audio']['sha256'])
        count+=1
    if not count:raise ValueError('工程尚无mouth图层 请先导入获准使用的角色和嘴型精灵')
    p['revision']=p.get('revision',0)+1;write(path,p)
    from package import build_html
    build_html(path);return count
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project',required=True);a=ap.parse_args()
    from lib.environment import bootstrap_cli
    bootstrap_cli(Path(a.project).resolve().parent)
    try:print(refresh(a.project),'个镜头口型已刷新')
    except Exception as e:ap.exit(1,str(e)+'\n')
