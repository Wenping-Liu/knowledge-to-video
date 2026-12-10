"""Keep Japanese tokenization lazy; Chinese alignment need not load DyNet on Windows."""
import importlib.util
from pathlib import Path
spec=importlib.util.find_spec('qwen_asr')
if not spec or not spec.origin:raise RuntimeError('qwen-asr未安装')
p=Path(spec.origin).parent/'inference/qwen3_forced_aligner.py'
s=p.read_text(encoding='utf-8')
if '\nimport nagisa\n' in s:
    marker='    def tokenize_japanese(self, text: str) -> List[str]:\n'
    if marker not in s:raise RuntimeError('对齐库结构已变化 需核对兼容补丁')
    fixed=s.replace('\nimport nagisa\n','\n# KTV: load Japanese-only dependency lazily for Windows Unicode paths.\n').replace(marker,marker+'        import nagisa\n')
    compile(fixed,str(p),'exec')
    backup=p.with_suffix('.py.ktv-original')
    if not backup.exists():backup.write_text(s,encoding='utf-8')
    p.write_text(fixed,encoding='utf-8')
print('中文语音对齐依赖已就绪')
