"""サイトに置く版を作る（1ファイルではなく、曲・映像・画像を別ファイルに分ける）。
使い方: python tools/build_web.py 出力フォルダ
選んだ曲だけ読み込むので開くのが速く、1ファイル25MBの上限にもかからない。"""
import re,shutil,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
out=Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
s=(root/'src.html').read_bytes().decode('utf8')
def r(a,b):
    global s
    if s.count(a)!=1:sys.exit(f'src.html の作りが変わっています（{s.count(a)}か所）: {a}')
    s=s.replace(a,b)
r('<title>GARARI（ガラリ）</title>','''<title>GARARI（ガラリ）｜遊び方が、ガラリと変わる音ゲー</title>
<meta name=description content="遊び方が、ガラリと変わる音ゲー。ブラウザですぐ遊べる。鍵盤・太鼓・ルーレット・トンネル・提灯斬りと、曲の途中で次々に切り替わる。全6曲、PCのキーボード用。">
<link rel=canonical href="https://omoroai.com/garari/"><link rel=icon href="data:,">
<meta property=og:type content=website><meta property=og:title content="GARARI（ガラリ）"><meta property=og:description content="遊び方が、ガラリと変わる音ゲー。ブラウザですぐ遊べる。全6曲、PCのキーボード用。"><meta property=og:url content="https://omoroai.com/garari/"><meta property=og:image content="https://omoroai.com/garari/ogp.jpg"><meta name=twitter:card content=summary_large_image>''')
r('<!doctype html>','<!doctype html><html lang=ja>')
# 映像は丸ごと取ってから再生する（配信側が途中からの読み出しに対応していなくても頭出しできる）
r(' src="data:video/mp4;base64,@@02.mp4@@"','')
r('original=[levels,parts,v.src]',"original=[levels,parts,'@@02.mp4@@']")
r('function selectSong(n){','''const media={};let want
function getMedia(u){return media[u]??=fetch(u).then(r=>{if(!r.ok)throw Error('読み込めませんでした');return r.blob()}).then(b=>URL.createObjectURL(b)).catch(e=>{delete media[u];throw e})}
function loadVideo(u){want=u;return getMedia(u).then(b=>{if(want===u&&v.src!==b)v.src=b})}
function selectSong(n){''')
r(' v.src=data[2]\n'," v.removeAttribute('src');v.load();loadVideo(data[2]).catch(()=>{})\n")
r(' if(!track)track=await ac.decodeAudioData(Uint8Array.from(atob([',""" info.textContent='読み込み中…';await loadVideo(want)
 if(!track)track=await ac.decodeAudioData(await getBytes([""")
r('][song]),a=>a.charCodeAt(0)).buffer)','][song]))')
r('samples.map(s=>ac.decodeAudioData(Uint8Array.from(atob(s),a=>a.charCodeAt(0)).buffer))','samples.map(async s=>ac.decodeAudioData(await getBytes(s)))')
r('async function setup(){',"async function getBytes(u){let r=await fetch(u);if(!r.ok)throw Error('読み込めませんでした');return r.arrayBuffer()}\nasync function setup(){")
r('</style><main>','@media(hover:none){footer:after{content:"スマホは AUTO PLAY のみ。遊ぶにはPCのキーボードが必要です";flex-basis:100%;margin-top:.5cqw}footer{flex-wrap:wrap}}\n</style><main>')
s=re.sub(r'data:[\w/+.-]+;base64,(?=@@)','',s)
used=set()
def f(m):
    n=m[1]
    if n.endswith('.json'):return (root/'charts'/n).read_text('utf8')
    p=root/'assets/small'/n
    if not p.exists():p=root/'assets'/n
    shutil.copyfile(p,out/n);used.add(n);return n
s=re.sub(r'@@([\w.-]+)@@',f,s)
shutil.copyfile(root/'assets/ogp.jpg',out/'ogp.jpg')
(out/'index.html').write_bytes(s.encode('utf8'))
print(len(used),'個の素材と index.html を',out,'に出力')
