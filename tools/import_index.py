"""完成品の index.html だけを渡されたとき、素材と src.html に分解して取り込む。
使い方: python tools/import_index.py 渡された/index.html
終わったら git diff で中身を確かめる。取り込み前の版は git に残っている。"""
import base64,hashlib,re,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
given=Path(sys.argv[1]).resolve()
if given==root/'index.html':sys.exit('trio の外にあるファイルを指定してください')
if subprocess.run(['git','status','--porcelain'],cwd=root,capture_output=True,text=True).stdout.strip():
    sys.exit('コミットしていない変更があります。先にコミットしてください')
html=given.read_bytes().decode('utf8')
names=[n for n in re.findall(r'@@([\w.-]+)@@',(root/'src.html').read_text('utf8')) if not n.endswith('.json')]
def path(n):
    p=root/'assets/small'/n
    return p if p.exists() else root/'assets'/n
known={hashlib.md5(path(n).read_bytes()).hexdigest():n for n in names}
def ext(b):
    if b[8:12]==b'WEBP':return 'webp'
    if b[8:12]==b'WAVE':return 'wav'
    if b[:4]==b'\x89PNG':return 'png'
    if b[:3]==b'\xff\xd8\xff':return 'jpg'
    if b[:3]==b'ID3' or b[:2] in(b'\xff\xfb',b'\xff\xf3'):return 'mp3'
    if b[4:8]==b'ftyp':return 'm4a' if b[8:11]==b'M4A' else 'mp4'
    if b[:4]==b'\0\1\0\0':return 'ttf'
    return 'bin'
pat=re.compile(r'[A-Za-z0-9+/]{1500,}={0,2}')
blobs=[base64.b64decode(m[0]) for m in pat.finditer(html)]
found=[known.get(hashlib.md5(b).hexdigest()) for b in blobs]
# 中身が変わった素材は、数と種類の並びが同じときだけ元の名前に対応させる
same=len(blobs)==len(names) and all(ext(b)==n.split('.')[-1] and f in(None,n) for b,n,f in zip(blobs,names,found))
out=[]
for i,(b,f) in enumerate(zip(blobs,found)):
    n=f or (names[i] if same else f'new_{hashlib.md5(b).hexdigest()[:8]}.{ext(b)}')
    if not f:
        (path(n) if same else root/'assets'/n).write_bytes(b);print('素材を更新:' if same else '新しい素材:',n)
    out.append(n)
it=iter(out);src=pat.sub(lambda m:f'@@{next(it)}@@',html)
for c in sorted((root/'charts').glob('*.json')):
    t=c.read_text('utf8')
    if t in src:src=src.replace(t,f'@@{c.name}@@',1)
    else:print('注意: 譜面',c.name,'が変わっているため src.html に直接入ったままです')
(root/'src.html').write_bytes(src.encode('utf8'))
subprocess.run([sys.executable,str(root/'build.py')],check=True)
if (root/'index.html').read_bytes()!=given.read_bytes():sys.exit('失敗: 組み立て直しても元と一致しません')
print('OK: 渡された index.html と完全に一致しました')
