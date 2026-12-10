"""Run in the separate qwen-asr environment to avoid qwen-tts dependency conflicts."""
import json,sys
from pathlib import Path
import torch
from qwen_asr import Qwen3ForcedAligner
model,audio,text,output=sys.argv[1:]
engine=Qwen3ForcedAligner.from_pretrained(model,dtype=torch.float32,device_map='cpu',attn_implementation='eager')
result=engine.align(audio=audio,text=Path(text).read_text(encoding='utf-8'),language='Chinese')[0]
Path(output).write_text(json.dumps([{'text':w.text,'start':w.start_time,'end':w.end_time} for w in result.items],ensure_ascii=False),encoding='utf-8')
