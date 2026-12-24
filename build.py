"""src.html + assets/ + charts/*.json → index.html（1ファイルで動く完成版）"""
import re,base64
from pathlib import Path
here=Path(__file__).parent
def rep(m):
    f=m.group(1)
    if f.endswith('.json'): return (here/'charts'/f).read_text('utf8')
    p=here/'assets'/'small'/f   # 軽くした版（AV1・AAC128k）があればそちらを使う。原本は assets/ 直下
    if not p.exists(): p=here/'assets'/f
    return base64.b64encode(p.read_bytes()).decode()
s=re.sub(r'@@([\w.-]+)@@',rep,(here/'src.html').read_text('utf8'))
(here/'index.html').write_text(s,'utf8',newline='')
print('index.html',len(s)//1000000,'MB')
