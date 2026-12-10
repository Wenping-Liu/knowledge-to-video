"""Prepare the acoustic aligner; keep Torch ASR separate from Torch TTS version pins."""
import json,os,subprocess,sys
from pathlib import Path
from lib.environment import runtime_home
from lib.project_data import read,write

def prepare(cfg,home):
    home=Path(home);env=os.environ.copy()
    for k in ['HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE']:env.pop(k,None)
    backend=cfg['voiceBackend'];py=cfg['python']
    if backend=='mlx':
        repo='mlx-community/Qwen3-ForcedAligner-0.6B-8bit';revision='0e1a68e91d815300c7c9754b2a7639378b23db15';align_py=py
        target=home/'models/Qwen3-ForcedAligner-0.6B-8bit'
    else:
        folder=home/'venv-align-qwen';align_py=str(folder/('Scripts/python.exe' if os.name=='nt' else 'bin/python'))
        if not Path(align_py).is_file():subprocess.run([py,'-m','venv',str(folder)],check=True)
        subprocess.run([align_py,'-m','pip','install','qwen-asr==0.0.6','torch>=2.5,<3','numpy>=1.26,<3','huggingface-hub>=0.34,<1'],env=env,check=True)
        subprocess.run([align_py,str(Path(__file__).with_name('patch_aligner.py'))],env=env,check=True)
        repo='Qwen/Qwen3-ForcedAligner-0.6B';revision='';target=home/'models/Qwen3-ForcedAligner-0.6B'
    previous=cfg.get('alignmentModelPath')
    if previous and (Path(previous)/'config.json').is_file() and cfg.get('alignmentBackend',backend)==backend:target=Path(previous)
    if not (target/'config.json').is_file():
        code="import sys;from huggingface_hub import snapshot_download;snapshot_download(sys.argv[1],local_dir=sys.argv[2],revision=sys.argv[3] or None,token=False)"
        subprocess.run([align_py,'-c',code,repo,str(target),revision],env=env,check=True)
    cfg.update(alignmentModelPath=str(target),alignmentPython=align_py,alignmentBackend=backend)
    return cfg
if __name__=='__main__':
    p=runtime_home()/'runtime.settings.json';cfg=prepare(read(p),runtime_home());write(p,cfg);print('声学对齐环境已准备')
