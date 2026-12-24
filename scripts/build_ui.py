import base64
import os

SRC = "/working_dir/c_d801f251b158acea/user_uploaded_files/ttl=63d/user_uploaded/index.html"
INTER = "/working_dir/c_d801f251b158acea/artifacts/file_generation/ttl=63d/intermediate"
OUT = "/working_dir/c_d801f251b158acea/artifacts/file_generation/ttl=63d/output/index.html"

os.makedirs(os.path.dirname(OUT), exist_ok=True)

def load_data_uri(fn, mime="image/webp"):
    with open(os.path.join(INTER, fn), "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")

ROULETTE_URI = load_data_uri("ui_roulette.webp")
MASH_URI = load_data_uri("ui_mash.webp")
BURST_URI = load_data_uri("ui_burst.webp")
KEYS_FRAME_URI = load_data_uri("ui_keys_frame.webp")
ORB_F_URI = load_data_uri("ui_orb_f.webp")
ORB_J_URI = load_data_uri("ui_orb_j.webp")
NOTE_D_URI = load_data_uri("ui_note_d.webp")
NOTE_F_URI = load_data_uri("ui_note_f.webp")
NOTE_J_URI = load_data_uri("ui_note_j.webp")
NOTE_K_URI = load_data_uri("ui_note_k.webp")
NOTE_SPACE_URI = load_data_uri("ui_note_space.webp")
RETICLE_URI = load_data_uri("ui_reticle.webp")
JUST_URI = load_data_uri("ui_just.webp")

NEW_CSS = r"""*{box-sizing:border-box}
:root{
  --cyan:#4db8ff;
  --coral:#ff5d52;
  --mint:#4fe08f;
  --violet:#b99aff;
  --gold:#ffd23f;
  --chrome:linear-gradient(135deg,#ffffff 0%,#d7e2ec 35%,#7c8b9c 55%,#f3f7fb 80%,#9fb0c3 100%);
}
body{margin:0;background:#05070b;display:grid;place-items:center;height:100vh;overflow:hidden;font-family:ShiftFace,system-ui,sans-serif}
main{position:relative;width:min(100vw,177.77vh);aspect-ratio:16/9;overflow:hidden;background:#07090f;container-type:inline-size;box-shadow:0 0 60px #000c}
canvas,video,section{position:absolute;inset:0;width:100%;height:100%}
video{background:#05070b;filter:brightness(.82) saturate(.92) contrast(1.04);transition:filter .35s ease}
main:has(section:not([style*="none"])) canvas{visibility:hidden}
main:has(section:not([style*="none"])) video{clip-path:none;filter:brightness(.62) saturate(1.08) contrast(1.06);z-index:0;pointer-events:none}

/* ===== NEO-CHROME ARCADE MENU ===== */
section{
  display:grid;
  color:#f4f7fb;
  font:1.15cqw ShiftFace,Arial,sans-serif;
  isolation:isolate;
  background:
    radial-gradient(ellipse 65% 85% at 24% 50%,rgba(10,16,28,.72),transparent 72%),
    linear-gradient(95deg,rgba(6,9,15,.88) 0%,rgba(9,13,22,.52) 48%,rgba(6,9,15,.18) 100%);
}
section:before{
  content:"";position:absolute;inset:0;pointer-events:none;z-index:0;
  background:repeating-linear-gradient(0deg,rgba(255,255,255,.022) 0 1px,transparent 1px 3px);
}
section:after{display:none}

article{
  position:absolute;left:3.6%;top:5.5%;width:45%;height:89%;
  padding:2cqw 2.2cqw;
  display:flex;flex-direction:column;justify-content:space-between;
  border-radius:1.35cqw;
  background:
    linear-gradient(155deg,rgba(255,255,255,.13) 0%,rgba(255,255,255,.03) 36%,rgba(77,184,255,.05) 75%,rgba(255,93,82,.06) 100%),
    rgba(9,13,22,.68);
  -webkit-backdrop-filter:blur(2.1cqw) saturate(1.35);
  backdrop-filter:blur(2.1cqw) saturate(1.35);
  border:1px solid rgba(255,255,255,.22);
  box-shadow:
    0 1.6cqw 4.5cqw rgba(0,0,0,.68),
    inset 0 1px 0 rgba(255,255,255,.38),
    inset 0 -1px 0 rgba(77,184,255,.16);
  z-index:2;
}
/* Chrome corner HUD brackets on menu card */
article:before,article:after{
  content:"";position:absolute;width:1.6cqw;height:1.6cqw;pointer-events:none;
}
article:before{top:-1px;left:-1px;border-top:2px solid #4db8ff;border-left:2px solid #4db8ff;border-top-left-radius:1.35cqw}
article:after{bottom:-1px;right:-1px;border-bottom:2px solid #ff5d52;border-right:2px solid #ff5d52;border-bottom-right-radius:1.35cqw}

header,nav,.pick,label,footer{display:flex;align-items:center;justify-content:space-between}

/* Track selector tabs */
header{gap:.5cqw;padding:0;border:none}
header button{
  flex:1;
  position:relative;
  font:700 1.05cqw/1.2 ShiftFace,"Hiragino Sans",sans-serif;
  letter-spacing:.04em;
  text-align:center;
  padding:.68cqw .55cqw;
  color:rgba(240,246,255,.76);
  background:rgba(255,255,255,.06);
  border:1px solid rgba(255,255,255,.16);
  border-radius:.68cqw;
  white-space:nowrap;
  cursor:pointer;
  transition:all .18s ease;
}
header button:hover{
  background:rgba(255,255,255,.14);
  border-color:rgba(255,255,255,.38);
  color:#fff;
  transform:translateY(-1px);
}
header button.active{
  background:linear-gradient(135deg,#ffffff 0%,#dff1ff 100%);
  color:#0a0e17;
  border-color:#fff;
  box-shadow:0 0 1.4cqw rgba(77,184,255,.45),inset 0 -2px 0 rgba(77,184,255,.4);
}

/* Title & live readout */
.title-wrap{padding:.2cqw 0}
.kicker{
  display:flex;align-items:center;gap:.5cqw;
  font:700 .82cqw/1 monospace;letter-spacing:.18em;
  color:rgba(77,184,255,.9);text-transform:uppercase;margin-bottom:.42cqw;
}
.kicker:before{content:"";width:1.4cqw;height:2px;background:linear-gradient(90deg,#4db8ff,#ff5d52);border-radius:2px}
h1{
  font:normal 5.8cqw/.94 ShiftFace,sans-serif;
  margin:0;letter-spacing:-.02em;
  background:linear-gradient(180deg,#ffffff 0%,#e5eef7 60%,#a8bdd3 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 .25cqw .9cqw rgba(0,0,0,.6));
}
h1.jp{
  font:900 5.1cqw/1.08 "Yu Mincho","Hiragino Mincho ProN",serif;
  letter-spacing:.06em;
  background:linear-gradient(180deg,#ffffff 0%,#eef5ff 58%,#b9cce0 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
}
#info{
  display:inline-flex;align-items:center;gap:.55cqw;
  margin-top:.65cqw;padding:.38cqw .8cqw;
  border-radius:.45cqw;
  background:rgba(7,12,22,.62);
  border:1px solid rgba(255,255,255,.16);
  font:700 .95cqw/1.2 monospace;letter-spacing:.06em;
  color:#e8f2ff;
}

/* Mode guide strip */
nav{
  display:grid;grid-template-columns:repeat(4,1fr);gap:.5cqw;
  border-block:1px solid rgba(255,255,255,.14);
  padding:.9cqw 0;
}
nav span{
  display:flex;flex-direction:column;gap:.35cqw;
  padding:.5cqw .55cqw;
  border-radius:.55cqw;
  background:rgba(255,255,255,.045);
  border:1px solid rgba(255,255,255,.1);
  font:700 .95cqw/1 ShiftFace,sans-serif;
  letter-spacing:.08em;color:rgba(255,255,255,.92);
}
small{display:flex;align-items:center;flex-wrap:wrap;gap:.18cqw;font:600 .84cqw/1.2 "Hiragino Sans",Arial,sans-serif;color:rgba(225,236,248,.82);margin:0}
kbd{
  display:inline-grid;place-items:center;
  min-width:1.45em;padding:.14em .34em;
  font:800 .86cqw/1 ShiftFace,Arial,sans-serif;
  color:#090d16;border-radius:.28cqw;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.65),0 2px 0 rgba(0,0,0,.45);
  margin:0;
}

/* Difficulty & Play buttons */
button{cursor:pointer;font:inherit;color:inherit;background:none;border:none;text-align:left}
button:focus-visible{outline:2px solid #4db8ff;outline-offset:2px}
.pick{border:none;gap:.65cqw}
.pick button{
  width:50%;
  padding:.82cqw 1.05cqw;
  font:700 1.38cqw/1.1 ShiftFace,sans-serif;
  letter-spacing:.05em;
  border-radius:.72cqw;
  border:1px solid rgba(255,255,255,.2);
  background:rgba(255,255,255,.07);
  color:#eef4fc;
  transition:all .16s ease;
}
.pick button:hover{
  background:rgba(255,255,255,.15);
  border-color:rgba(255,255,255,.42);
  transform:translateY(-1px);
}
.pick button.sel{
  background:linear-gradient(135deg,rgba(77,184,255,.26),rgba(255,255,255,.16));
  color:#fff;
  border-color:#4db8ff;
  box-shadow:0 0 1.2cqw rgba(77,184,255,.32),inset 0 1px 0 rgba(255,255,255,.4);
}
em{float:right;font:700 .95cqw/1.5 monospace;opacity:.85}

.pick #start{
  background:linear-gradient(135deg,#ff6a5b 0%,#ff473a 55%,#ff8552 100%);
  color:#0a0d14;
  border:1px solid #ffb3a8;
  box-shadow:0 .4cqw 1.8cqw rgba(255,93,82,.45),inset 0 1px 0 rgba(255,255,255,.55);
  font-size:1.58cqw;
}
.pick #start:hover{
  filter:brightness(1.08);
  box-shadow:0 .5cqw 2.2cqw rgba(255,93,82,.65),inset 0 1px 0 rgba(255,255,255,.7);
}
.pick #watch{
  background:linear-gradient(135deg,rgba(77,184,255,.2),rgba(14,22,38,.72));
  border:1px solid rgba(77,184,255,.52);
  color:#e8f6ff;
  font-size:1.45cqw;
}
.pick #watch:hover{
  background:linear-gradient(135deg,rgba(77,184,255,.34),rgba(20,32,54,.84));
  border-color:#7cd0ff;
}
#start:after,#watch:after{content:'↗';float:right;font:700 1.45cqw Arial}

/* Sliders */
aside{
  display:grid;grid-template-columns:1fr 1fr;gap:.8cqw;
  padding:.55cqw .8cqw;
  border-radius:.68cqw;
  background:rgba(6,10,18,.48);
  border:1px solid rgba(255,255,255,.1);
}
label{font:600 .88cqw "Hiragino Sans",Arial,sans-serif;color:rgba(232,240,250,.88);gap:.45cqw}
input[type=range]{
  width:8.6cqw;margin:0;height:.42cqw;
  accent-color:#4db8ff;cursor:pointer;
}
output{font:700 .88cqw monospace;min-width:3.8cqw;text-align:right;color:#8ad4ff}

/* Footer shortcut bar */
footer{
  font:600 .85cqw "Hiragino Sans",Arial,sans-serif;
  border-top:1px solid rgba(255,255,255,.14);
  padding-top:.72cqw;
  color:rgba(220,232,246,.78);
}
footer span{
  padding:.22cqw .5cqw;border-radius:.36cqw;
  background:rgba(255,255,255,.05);
  border:1px solid rgba(255,255,255,.08);
}
"""

NEW_MENU_HTML = """<section id=menu><article>
<header><button id=one>01　REPLACEABLE</button><button id=two>02　共依存</button><button id=three>03　全動おじさん</button></header>
<div class=title-wrap><div class=kicker>NEO-ARCADE RHYTHM SYSTEM // 03 TRACKS</div><h1>REPLACEABLE</h1><div id=info>NORMAL / 150 BPM / 213 NOTES</div></div>
<nav><span>KEYS<small><kbd style="background:#4fe08f">D</kbd><kbd style="background:#ff5d52">F</kbd><kbd style="background:#4db8ff">J</kbd><kbd style="background:#b99aff">K</kbd></small></span><span>ROULETTE<small>真上で SPACE</small></span><span>DRUM<small><kbd style="background:#ff5d52">F</kbd>ドン <kbd style="background:#4db8ff">J</kbd>カッ</small></span><span id="traceHelp">TRACE<small><kbd style="background:#ff5d52">←</kbd><kbd style="background:#ffd23f">↓</kbd><kbd style="background:#4fe08f">↑</kbd><kbd style="background:#4db8ff">→</kbd></small></span></nav>
<div class=pick><button id=easy class=sel>NORMAL <em>213</em></button><button id=harder>HARD + SPACE <em>312</em></button></div>
<aside><label>打音<input id=volumeFX type=range min=0 max=150 value=100><output id=gainLabel>100%</output></label><label title="＋で遅く">判定・表示<input type=range min=-200 max=200 step=5 value=0 id=delayMs><output id=delayValue>0 ms</output></label></aside>
<div class=pick><button id=start>PLAY</button><button id=watch>AUTO PLAY</button></div>
<footer><span>P 停止 / 再開</span><span id=tip>白いノーツは SPACE</span><span>R リトライ</span><span>Esc メニュー</span></footer>
</article></section></main>"""

NEW_RENDER_JS = f"""// ===== NEO-CHROME ARCADE UI (AI-Generated Sprites + Precision HUD) =====
const WH='#ffffff',DK='#090d16',JL=560,CY='#4db8ff'
let bgSource=null   // 動画書き出しのときだけ差し替える
const soft=document.createElement('canvas');soft.width=160;soft.height=90;const sc=soft.getContext('2d')
const hexa=(c,a)=>c+Math.round(255*Math.max(0,Math.min(1,a))).toString(16).padStart(2,'0')
function mincho(x,y,s,h,c,align='left'){{X.save();X.font='700 '+h+'px "Yu Mincho","Hiragino Mincho ProN",serif';X.textAlign=align;X.textBaseline='middle';X.fillStyle=c;X.fillText(s,x,y);X.restore()}}

// Preload embedded AI-generated UI sprites
const mkImg=u=>{{let i=new Image();i.src=u;return i}}
const UI_ROULETTE=mkImg("{ROULETTE_URI}")
const UI_MASH=mkImg("{MASH_URI}")
const UI_BURST=mkImg("{BURST_URI}")
const UI_KEYS_FRAME=mkImg("{KEYS_FRAME_URI}")
const UI_ORB_F=mkImg("{ORB_F_URI}")
const UI_ORB_J=mkImg("{ORB_J_URI}")
const UI_NOTES=[mkImg("{NOTE_D_URI}"),mkImg("{NOTE_F_URI}"),mkImg("{NOTE_J_URI}"),mkImg("{NOTE_K_URI}")]
const UI_NOTE_SPACE=mkImg("{NOTE_SPACE_URI}")
const UI_RETICLE=mkImg("{RETICLE_URI}")
const UI_JUST=mkImg("{JUST_URI}")

function arc(x,y,r,f,s,l=1,a=0,b=2*pi){{X.beginPath();X.arc(x,y,r,a,b);if(f){{X.fillStyle=f;X.fill()}}if(s){{X.strokeStyle=s;X.lineWidth=l;X.stroke()}}}}
function glass(path,tint=.48,edge=.36,y0=0,y1=720){{
  X.save();X.beginPath();path();X.save();X.clip();
  X.drawImage(soft,0,0,1280,720);
  X.fillStyle=hexa(DK,tint);X.fillRect(0,0,1280,720);
  let g=X.createLinearGradient(0,y0,0,y1);
  g.addColorStop(0,'#ffffff26');g.addColorStop(.32,'#ffffff0a');g.addColorStop(.75,'#4db8ff08');g.addColorStop(1,'#00000028');
  X.fillStyle=g;X.fillRect(0,0,1280,720);X.restore();
  if(edge){{X.beginPath();path();X.strokeStyle=hexa(WH,edge);X.lineWidth=1.4;X.stroke()}}
  X.restore();
}}
const gbox=(x,y,w,h,r,t,e)=>glass(()=>X.roundRect(x,y,w,h,r),t,e,y,y+h)
const gdisc=(x,y,r,t,e)=>glass(()=>X.arc(x,y,r,0,2*pi),t,e,y-r,y+r)
function rr(x,y,w,h,r,f,s,l=1){{X.beginPath();X.roundRect(x,y,w,h,r);if(f){{X.fillStyle=f;X.fill()}}if(s){{X.strokeStyle=s;X.lineWidth=l;X.stroke()}}}}

// Glossy beveled neon pill note
function neonNote(x,y,w,h,r,c,label,fs,isSpace,laneIdx=-1){{
  X.save();
  let sp=isSpace?UI_NOTE_SPACE:(laneIdx>=0&&laneIdx<4?UI_NOTES[laneIdx]:null);
  if(sp&&sp.complete&&sp.naturalWidth){{
    X.shadowColor=hexa(c,isSpace?.55:.72);X.shadowBlur=12;
    X.drawImage(sp,x-3,y-2,w+6,h+4);
    X.shadowBlur=0;
    X.strokeStyle='#050810cc';X.lineWidth=3.5;X.font=fs+'px ShiftFace';X.textAlign='center';X.textBaseline='middle';
    X.strokeText(label,x+w/2,y+h/2+1);
    words(x+w/2,y+h/2+1,label,fs,WH);
  }}else{{
    rr(x,y,w,h,r,c,'#080c14',1.6);words(x+w/2,y+h/2+1,label,fs,DK);
  }}
  X.restore();
}}

// Tactile backlit arcade receptor keycap
function keycap(x,y,w,h,r,c,label,fs,p){{
  X.save();
  let dy=p*3;
  // Base shadow
  rr(x,y+4,w,h,r,'#05080f99');
  // Body
  let g=X.createLinearGradient(x,y+dy,x,y+dy+h);
  if(p>.05){{
    g.addColorStop(0,hexa(WH,.35+.55*p));
    g.addColorStop(.35,hexa(c,.45+.5*p));
    g.addColorStop(1,hexa(c,.2+.65*p));
    X.shadowColor=hexa(c,.9*p);X.shadowBlur=20*p;
  }}else{{
    g.addColorStop(0,'#ffffff1c');g.addColorStop(1,'#0a101d99');
  }}
  rr(x,y+dy,w,h,r,g,hexa(p>.1?WH:c,p>.1?.95:.65),p>.1?2:1.4);
  X.shadowBlur=0;
  // Bottom accent LED bar
  rr(x+w*.22,y+dy+h-6,w*.56,3,2,hexa(c,.55+.45*p));
  words(x+w/2,y+dy+h/2-1,label,fs,p>.35?DK:WH);
  X.restore();
}}

// Corner HUD brackets helper
function brackets(x,y,w,h,len,c,lw=2){{
  X.save();X.strokeStyle=c;X.lineWidth=lw;X.beginPath();
  X.moveTo(x,y+len);X.lineTo(x,y);X.lineTo(x+len,y);
  X.moveTo(x+w-len,y);X.lineTo(x+w,y);X.lineTo(x+w,y+len);
  X.moveTo(x,y+h-len);X.lineTo(x,y+h);X.lineTo(x+len,y+h);
  X.moveTo(x+w-len,y+h);X.lineTo(x+w,y+h);X.lineTo(x+w,y+h-len);
  X.stroke();X.restore();
}}

// 向き 0← 1↓ 2↑ 3→ 。r は半径
function arrow(x,y,r,dir,fill,edge,w=3){{
  X.save();X.translate(x,y);X.rotate([pi,pi/2,-pi/2,0][dir]);
  X.beginPath();
  for(let [a,b] of [[1,0],[.04,-.94],[.04,-.36],[-.92,-.36],[-.92,.36],[.04,.36],[.04,.94]])X.lineTo(a*r,b*r);
  X.closePath();X.lineJoin='round';
  if(edge){{X.strokeStyle=edge;X.lineWidth=w;X.stroke()}}
  let g=X.createLinearGradient(-r,-r,r,r);g.addColorStop(0,'#ffffff');g.addColorStop(.28,fill);g.addColorStop(1,fill);
  X.fillStyle=g;X.fill();
  X.restore();
}}
function shade(on){{X.shadowColor=on?'#000000e0':'transparent';X.shadowBlur=on?16:0}}
let gauge=0
function render(t,auto){{
 const S=SONGS[song]
 X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;shade(0);X.clearRect(0,0,1280,720);X.lineCap='round';X.imageSmoothingQuality='high'
 sc.filter='blur(2.5px)';try{{sc.drawImage(bgSource||v,-5,-3,170,96)}}catch{{}}
 let now=performance.now(),dt=Math.min(.05,(now-(render.was||0))/1000);render.was=now;bump*=Math.exp(-dt*14)
 let k=Math.max(0,cuts.findLastIndex(x=>x<=t+S.lead)),m=parts[k][1],next=parts[k+1]
 let show=(k===0?1:smooth((t-cuts[k]+S.lead)/.14))*(next?1-smooth((t-next[0]+S.out)/.14):1)
 for(let e of special)if(e.m==5&&t>e.t-.3&&t<e.t+e.d+.1)show*=1-smooth((t-e.t+.3)/.16)
 let idx=Math.max(0,beats.findLastIndex(x=>x<=t))
 let phase=song?((t-beats[idx])/(idx===beats.length-1?S.beat:beats[idx+1]-beats[idx])+3)%1:((t+.193+.000025*t)/.4%1+1)%1
 let beatPulse=Math.pow(1-phase,3)
 let ev=[];for(let e of chart){{if(e.t>t+.95)break;if(e.m!=5&&e.t>=t-.25&&e.t>=cuts[k]&&(!next||e.t<next[0]))ev.push(e)}}
 let hit=e=>auto?e.t<=t+.0001:e.ok,live=e=>!hit(e)&&!(!auto&&e.done)
 let after=e=>hit(e)?Math.max(0,1-(t-(auto?e.t:e.at??e.t))/.22):0
 let push=c=>Math.max(0,1-(now-(pressed[c]??-1e6))/120)
 const box=(x,y,w,h,c)=>{{X.fillStyle=c;X.fillRect(x,y,w,h)}}

 // Top & bottom cinematic HUD shading
 {{
   let z=X.createLinearGradient(0,0,0,136);z.addColorStop(0,'#050810a8');z.addColorStop(1,'#0000');box(0,0,1280,136,z);
   z=X.createLinearGradient(0,590,0,720);z.addColorStop(0,'#0000');z.addColorStop(1,'#050810b0');box(0,590,1280,130,z);
 }}

 // Prismatic AI-sprite hit burst + shockwave ring
 const ripple=(x,y,g,c,r0,r1)=>{{
   if(g<=0)return;
   let u=1-g*g;
   if(UI_BURST.complete&&UI_BURST.naturalWidth){{
     X.save();
     X.globalCompositeOperation='lighter';
     X.globalAlpha=Math.min(1,g*1.15);
     X.translate(x,y);X.rotate(u*.55);
     let sz=(r0*1.6+(r1-r0)*1.9*u)*2;
     X.drawImage(UI_BURST,-sz/2,-sz/2,sz,sz);
     X.restore();
   }}
   X.save();
   X.shadowColor=hexa(c,.85);X.shadowBlur=12;
   arc(x,y,r0+(r1-r0)*u,null,hexa(c,g*.92),1.5+3.5*g);
   X.restore();
 }}

 // ===== MODE: KEYS / KEYS + SPACE =====
 if(m=='K'||m=='M'){{X.save();X.globalAlpha=show
  let keyX=j=>640+(j-1.5)*119+(m=='M'?(j<2?-56:56):0),l=keyX(0)-64,r=keyX(3)+64,W=r-l
  // Sleek obsidian highway deck
  gbox(l,-20,W,672,18,.68,.42)
  // 2K Pro Cyber-Chrome Highway Frame (judgement bar aligned to JL=560)
  if(UI_KEYS_FRAME.complete&&UI_KEYS_FRAME.naturalWidth){{
    let fw=W/0.72,fh=700;
    X.drawImage(UI_KEYS_FRAME,640-fw/2,-18,fw,fh);
  }}else{{
    let railG=X.createLinearGradient(0,0,0,652);railG.addColorStop(0,'#4db8ff88');railG.addColorStop(.55,'#ffffffcc');railG.addColorStop(1,'#ff5d52aa')
    box(l,0,3,652,railG);box(r-3,0,3,652,railG)
  }}
  let cols=[0,1,2,3].map(j=>({{x:keyX(j),c:keyColors[j],s:'DFJK'[j],key:LANES[j],on:e=>e.m==0&&e.j==j}}));
  if(m=='M')cols.push({{x:640,c:WH,s:'SPACE',key:'space',on:e=>e.m==1}})
  let xs=cols.map(q=>q.x).sort((a,b)=>a-b);
  for(let i=1;i<xs.length;i++)box((xs[i]+xs[i-1])/2,0,1,648,'#ffffff22')
  // Beat-synced grid lines
  for(let q=0;q<4;q++){{let y=JL-(q+1-phase)*545*S.beat;if(y>0)box(l+4,y,W-8,q===0?1.5:1,q===0?'#ffffff38':'#ffffff1c')}}
  // Luminous neon-chrome judgement bar
  X.save();X.shadowColor='#4db8ffaa';X.shadowBlur=14+8*beatPulse;
  let jg=X.createLinearGradient(l,JL,r,JL);jg.addColorStop(0,'#4db8ff');jg.addColorStop(.5,'#ffffff');jg.addColorStop(1,'#ff5d52')
  box(l+2,JL-2,W-4,4,jg);
  // Diamond judgement end-caps
  for(let ex of [l+2,r-2]){{X.save();X.translate(ex,JL);X.rotate(pi/4);rr(-5,-5,10,10,1,WH);X.restore()}}
  X.restore();

  for(let q of cols){{
   let mine=ev.filter(q.on),g=Math.max(0,...mine.map(after)),p=Math.max(g,push(q.key)),w=q.s=='SPACE'?106:104
   // Hold notes with glowing energy core
   for(let e of special)if(q.on(e)&&e.t-t<1.05&&e.t+e.d>t&&e.t>=cuts[k]){{
    let dead=e.broken||(e.done&&!e.ok),y1=e.t<t?JL:JL-545*(e.t-t),y0=Math.max(-10,JL-545*(e.t+e.d-t)),h=Math.max(6,y1-y0)
    let col=dead?'#8a95a5':q.c
    rr(q.x-w/2+4,y0,w-8,h,10,hexa(col,dead?.18:e.holding?.65:.34),hexa(dead?'#8a95a5':e.holding?WH:col,dead?.35:.95),e.holding?2.5:1.6)
    if(!dead){{
      rr(q.x-w*.16,y0+4,w*.32,Math.max(2,h-8),4,hexa(WH,e.holding?.55:.24));
      words(q.x,Math.max(y0+26,Math.min(y1-30,JL-34)),q.s,28,e.holding?DK:WH);
    }}
    if(e.holding){{p=1;ripple(q.x,JL,((t*4.9)%1+1)%1<.5?.55:.3,WH,30,62)}}
   }}
   // Vertical lane light beam on press/hit
   if(p>0){{
     let z=X.createLinearGradient(0,JL-290,0,JL);z.addColorStop(0,hexa(q.c,0));z.addColorStop(.65,hexa(q.c,.16*p));z.addColorStop(1,hexa(q.c,.46*p));
     box(q.x-58,JL-290,116,290,z);
   }}
   // Falling neon notes
   for(let e of mine)if(live(e)){{
    let y=JL-545*(e.t-t);if(y<-24||y>640)continue
    if(e.m==1)neonNote(q.x-w/2,y-15,w,30,8,WH,'SPACE',20,true);
    else neonNote(q.x-w/2,y-18,w,36,10,q.c,q.s,28,false,'DFJK'.indexOf(q.s));
   }}
   // Tactile receptor keycap
   keycap(q.x-w/2,JL+15,w,56,11,q.c,q.s,q.s=='SPACE'?23:33,p)
   ripple(q.x,JL,g,q.c,18,58)
  }}
  X.restore()}}

 // ===== MODE: DRUM / DRUM + SPACE =====
 if(m=='D'||m=='B'){{X.save();X.globalAlpha=show
  let y=m=='B'?346:366,hx=227,sy=y+104,H=66,low=m=='B'?sy+34:y+H
  glass(()=>X.roundRect(-20,y-H,1320,low-y+H,0),.66,.35,y-H,low)
  // Chrome top & bottom conveyor rails
  let rg=X.createLinearGradient(0,0,1280,0);rg.addColorStop(0,'#ff5d52');rg.addColorStop(.2,'#ffffffcc');rg.addColorStop(.8,'#4db8ffaa');rg.addColorStop(1,'#ffffff30')
  box(0,y-H,1280,2.5,rg);box(0,low-2.5,1280,2.5,rg)
  if(m=='B')box(0,y+H+3,1280,1.5,'#ffffff38')
  for(let q=0;q<5;q++){{let x=hx+(q+1-phase)*1080*S.beat;if(x<1280)box(x,y-H+2,1,low-y+H-4,'#ffffff26')}}
  let h=ev.filter(e=>e.m==4&&after(e)>0).pop(),g=h?after(h):0,c=h&&h.j==1?rose:mint,sg=Math.max(0,...ev.filter(e=>e.m==1).map(after)),sp=Math.max(sg,push('space'))
  // Metallic target ring + rotating inner reticle
  X.save();X.shadowColor=g>0?hexa(c,.9):'#4db8ff66';X.shadowBlur=16;
  arc(hx,y,48,g>0?hexa(c,.55*g):'#0a101dc0',null,0);
  if(UI_RETICLE.complete&&UI_RETICLE.naturalWidth){{
    X.save();X.translate(hx,y);X.rotate(t*1.4);let rsz=126+g*14;X.drawImage(UI_RETICLE,-rsz/2,-rsz/2,rsz,rsz);X.restore();
  }}else{{arc(hx,y,53,null,WH,2.6)}}
  X.restore();
  if(m=='B')keycap(hx-52,sy-20,104,40,9,WH,'SPACE',19,sp)
  let kf=auto?(h&&h.j==1?g:0):push('f'),kj=auto?(h&&h.j!=1?g:0):push('j')
  for(let [x,s,q,p] of [[56,'F',rose,kf],[120,'J',mint,kj]])keycap(x-27,y-27,54,54,11,q,s,30,p)
  if(m=='B')words(88,sy+1,'SPACE',18,'#d0e4f8')
  // Glossy 3D drum orbs
  for(let e of ev.slice().reverse())if(live(e)){{
   let x=hx+1080*(e.t-t);if(x>1340||x<150)continue
   if(e.m==4){{
    let q=e.j==1?rose:mint;
    X.save();X.shadowColor=hexa(q,.75);X.shadowBlur=14;
    let osp=e.j==1?UI_ORB_F:UI_ORB_J;
    if(osp.complete&&osp.naturalWidth){{
      X.drawImage(osp,x-48,y-48,96,96);
      X.strokeStyle='#050810dd';X.lineWidth=4;X.font='40px ShiftFace';X.textAlign='center';X.textBaseline='middle';
      X.strokeText(e.j==1?'F':'J',x,y+2);
      words(x,y+2,e.j==1?'F':'J',40,WH);
    }}else{{arc(x,y,42,q,WH,3);words(x,y+2,e.j==1?'F':'J',42,DK)}}
    X.restore();
   }}else if(e.m==1){{
    neonNote(x-50,sy-16,100,32,8,WH,'SPACE',20,true);
   }}
  }}
  ripple(hx,y,g,c,48,92);ripple(hx,sy,m=='B'?sg:0,WH,28,60)
  X.restore()}}

 // ===== MODE: ROULETTE (AI-Generated Chrome Turntable Disc) =====
 if(m=='A'){{X.save();X.globalAlpha=show
  let cx=640,cy=350,R=188,top=-pi/2,g=Math.max(0,...ev.filter(e=>e.m==1).map(after)),p=Math.max(g,push('space'))
  // Frosted glass backing
  gdisc(cx,cy,252,.56,.25)
  // AI-generated rotating chrome-holographic turntable platter
  if(UI_ROULETTE.complete&&UI_ROULETTE.naturalWidth){{
    X.save();
    X.translate(cx,cy);X.rotate(t*2*pi/1.6);
    X.globalAlpha*=0.92;
    let d=504+beatPulse*6;
    X.drawImage(UI_ROULETTE,-d/2,-d/2,d,d);
    X.restore();
  }}
  // Crisp neon orbit rail
  arc(cx,cy,R,null,'#ffffff44',1.8)
  // Center SPACE tactile hub
  X.save();
  let hubR=82+p*5;
  X.shadowColor=p>0?'#4db8ffcc':'#000000cc';X.shadowBlur=p>0?24:14;
  let hg=X.createRadialGradient(cx,cy-22,6,cx,cy,hubR);
  hg.addColorStop(0,p>0?'#ffffff':'#223045e8');
  hg.addColorStop(1,p>0?'#8dd4ff':'#0a0f1ae8');
  arc(cx,cy,hubR,hg,p>0?WH:'#8ad4ffcc',p>0?3:2);
  arc(cx,cy,hubR-8,null,p>0?'#ffffffaa':'#ffffff30',1);
  words(cx,cy+2,'SPACE',34,p>.4?DK:WH);
  X.restore();

  // Approach energy arc
  let bs=ev.filter(e=>e.m==1&&live(e)&&e.t-t<.8);
  if(bs[0]){{
    X.save();X.shadowColor=rose;X.shadowBlur=12;
    arc(cx,cy,R,null,hexa(rose,.9),4.5,top-2*pi/1.6*Math.max(0,bs[0].t-t),top);
    X.restore();
  }}
  // 12-o'clock lock-on receptor
  X.save();X.shadowColor=g>0?'#ffffff':'#4db8ff';X.shadowBlur=16;
  arc(cx,cy-R,31,g>0?hexa(WH,.8*g):'#0a101dc8',WH,2.8);
  arc(cx,cy-R,23,null,hexa(CY,.85),1.5);
  X.restore();
  ripple(cx,cy-R,g,WH,29,76)
  // Orbiting notes
  for(let i=bs.length-1;i>=0;i--){{
    let d=bs[i].t-t,a=top-2*pi/1.6*d,nx=cx+Math.cos(a)*R,ny=cy+Math.sin(a)*R;
    X.save();X.globalAlpha*=smooth((.8-d)/.07);
    X.shadowColor=i?CY:rose;X.shadowBlur=i?10:16;
    arc(nx,ny,i?14:20,i?'#e6f5ff':rose,WH,i?1.5:2.8);
    if(!i)arc(nx,ny,8,'#ffffffcc');
    X.restore();
  }}
  X.restore()}}

 // ===== MODE: TRACE =====
 if(m=='T'){{X.save();X.globalAlpha=show;box(0,0,1280,720,'#060a1288')
  let todo=ev.filter(e=>live(e)&&e.t-t<.9).slice(0,song==2&&level?4:3),fade=[1,.82,.52,.28]
  // Glowing laser guide path
  for(let i=todo.length-1;i>0;i--){{
   let a=todo[i-1],b=todo[i];
   X.save();X.beginPath();X.moveTo(a.tx,a.ty);X.lineTo(b.tx,b.ty);
   X.strokeStyle=i==1?'#4db8ffaa':'#ffffff36';X.lineWidth=i==1?3.5:2;
   if(i==1){{X.shadowColor='#4db8ff';X.shadowBlur=10}}
   X.stroke();X.restore();
  }}
  // Cyber-reticle targets
  for(let i=todo.length-1;i>=0;i--){{
   let e=todo[i],x=e.tx,y=e.ty,u=Math.max(0,e.t-t)/.9,c=dirColors[e.j],r=i?42:52;
   X.save();X.globalAlpha*=fade[i]*smooth((1-u)*7);
   arc(x,y,r,'#090e18e8','#ffffff44',i?2.5:4);
   // 2K Pro Cyber Lock-On Reticle
   if(UI_RETICLE.complete&&UI_RETICLE.naturalWidth){{
     X.save();X.translate(x,y);X.rotate(t*(i?1.2:2.2));let rsz=(r+16)*2;X.drawImage(UI_RETICLE,-rsz/2,-rsz/2,rsz,rsz);X.restore();
   }}
   // Glowing countdown progress arc
   X.shadowColor=c;X.shadowBlur=i?8:16;
   arc(x,y,r,null,c,i?4.5:7.5,-pi/2,-pi/2+2*pi*(1-u));
   X.shadowBlur=0;
   arrow(x,y,i?21:29,e.j,i?hexa(c,.9):c,'#080c14',2);
   X.restore();
  }}
  // Flying comet arrows
  for(let i=todo.length-1;i>=0;i--){{
   let e=todo[i],u=Math.max(0,e.t-t)/.9,c=dirColors[e.j];
   X.save();X.globalAlpha*=(i?.82:1)*fade[i]*smooth((1-u)*7);
   let[x,y]=flight(e,u);
   if(!i){{
    let[x2,y2]=flight(e,u+.22),z=X.createLinearGradient(x,y,x2+.01,y2);
    z.addColorStop(0,hexa(c,.92));z.addColorStop(.5,hexa(WH,.45));z.addColorStop(1,hexa(c,0));
    X.beginPath();for(let q=0;q<=16;q++)X.lineTo(...flight(e,u+q*.013));
    X.lineCap='butt';X.lineJoin='round';X.strokeStyle=z;X.lineWidth=12;X.stroke();
   }}
   X.shadowColor=c;X.shadowBlur=i?8:18;
   arrow(x,y,i?26:37,e.j,c,WH,i?3:5.5);
   X.restore();
  }}
  for(let e of ev)ripple(e.tx,e.ty,after(e),dirColors[e.j],42,90)
  X.restore()}}

 // ===== MODE: 連打 / MASH (AI-Generated Molten Reactor Ring) =====
 let zone=special.find(e=>e.m==5&&t>e.t-.18&&t<e.t+e.d+.1),cy=m=='D'||m=='B'?196:318
 if(zone){{
  let e=zone,n=e.n||0,f=Math.min(1,n/e.goal),kick=Math.max(0,1-(now-(e.last||0))/100),R=206-6*kick
  X.save();X.globalAlpha=smooth((.18-(e.t-t))/.12)*(1-smooth((t-e.t-e.d)/.1))
  gdisc(640,350,R-14,.62,.28)
  // AI-generated glowing cyber reactor ring
  if(UI_MASH.complete&&UI_MASH.naturalWidth){{
    X.save();
    X.translate(640,350);X.rotate(t*(1.1+f*2.2));
    let sz=(R*2.42)+kick*18;
    X.drawImage(UI_MASH,-sz/2,-sz/2,sz,sz);
    X.restore();
  }}
  // Inner precision progress ring
  arc(640,350,R-26,null,'#ffffff24',7);
  if(f>0){{
    X.save();X.shadowColor=f>=1?'#ffffff':'#ff5d52';X.shadowBlur=18;
    arc(640,350,R-26,null,f>=1?WH:rose,7,-pi/2,-pi/2+2*pi*f);
    X.restore();
  }}
  if(kick>0)arc(640,350,R-32,hexa(f>=1?WH:rose,.28*kick))
  X.save();X.shadowColor=f>=1?'#4db8ff':'#ff5d52';X.shadowBlur=18;
  words(640,346,n+'',162+14*kick,WH);
  X.restore();
  words(640,446,f>=1?'MAX OVERDRIVE':'/ '+e.goal,28,f>=1?'#8ad4ff':'#ffffffc8');
  mincho(640,238,'連打',34,WH,'center')
  LANES.forEach((s,i)=>{{
    let p=e.last&&n%4==i?kick:0,x=508+i*88;
    keycap(x-36,584,72,50,10,keyColors[i],s.toUpperCase(),28,p);
  }})
  X.restore()}}

 // ===== NEO-ARCADE HUD OVERLAY =====
 // Top song timeline bar
 box(0,0,1280,4,'#ffffff20')
 {{
   let prog=Math.min(1,Math.max(0,t/duration)),pg=X.createLinearGradient(0,0,1280,0);
   pg.addColorStop(0,'#4db8ff');pg.addColorStop(1,'#ff5d52');
   box(0,0,1280*prog,4,pg);
   if(prog>0)arc(1280*prog,2,4,WH);
 }}

 // Top-left Track Title & Mode Badge
 shade(1)
 if(S.jp)mincho(44,44,S.name,30,WH);else words(44,44,S.name,28,WH,'left')
 shade(0)
 {{
   let tag=(autoplay?'AUTO · ':'')+(level?'HARD':'NORMAL');
   let tw=autoplay?144:86;
   rr(44,68,tw,24,6,'#090e18b8',level?'#ff5d52aa':'#4db8ffaa',1.2);
   words(44+tw/2,80,tag,15,level?'#ffb4ad':'#9ed8ff');
 }}

 // Top-right Score Panel
 shade(1)
 words(1236,24,'SCORE',14,'#8ad4ffcc','right')
 words(1236,56,String(points).replace(/\B(?=(\d{{3}})+$)/g,','),46,WH,'right')
 shade(0)
 {{let sg=X.createLinearGradient(1080,82,1236,82);sg.addColorStop(0,'#4db8ff00');sg.addColorStop(1,'#4db8ffbb');box(1080,82,156,2,sg)}}

 // Left CHAIN combo counter
 shade(1)
 if(!zone&&chain>1){{
   let multVal=mult(),mc=multVal>=4?'#ffd23f':multVal>=2?'#4db8ff':'#ffffff';
   X.save();X.shadowColor=hexa(mc,.55);X.shadowBlur=18;
   words(44,cy,chain+'',106+10*bump,WH,'left');
   X.restore();
   words(46,cy+68,'CHAIN',22,'#d0e4f8','left');
   if(multVal>1){{
     shade(0);rr(118,cy+56,52,24,6,hexa(mc,.22),hexa(mc,.9),1.3);
     words(144,cy+68,'×'+multVal,18,mc);shade(1);
   }}
 }}

 // Right Judgement Callout (with punchy scale-in)
 if(!zone&&when>=0&&t-when<.32&&last){{
   let el=t-when,pop=1+.22*Math.exp(-el*24),fadeOut=1-smooth((el-.18)/.14);
   let jc=last=='MISS'||last=='DROP'?rose:last=='GOOD'?'#ffd23f':'#8ad4ff';
   X.save();X.globalAlpha=fadeOut;X.translate(1236,cy);X.scale(pop,pop);
   if(last=='JUST'&&UI_JUST.complete&&UI_JUST.naturalWidth){{
     let jw=192,jh=jw*UI_JUST.naturalHeight/UI_JUST.naturalWidth;
     X.drawImage(UI_JUST,-jw,-jh/2,jw,jh);
   }}else{{
     X.shadowColor=hexa(jc,.9);X.shadowBlur=18;
     words(0,0,last,48,jc,'right');
   }}
   X.restore();
 }}

 // Bottom-right NEXT Mode Card
 let head=a=>{{let e=chart.find(e=>e.t>=a&&e.m!=5);return e?chart.filter(q=>q.t==e.t).sort((u,v)=>(u.m==1)-(v.m==1)||u.j-v.j):[]}}
 let mn=special.find(e=>e.m==5&&e.t>t&&e.t-t<1.7),left=mn?mn.t-t:next?chart.find(e=>e.t>=next[0]&&e.m!=5).t-t:99
 if(left<2.4){{
   let a=smooth((2.4-left)/.2);shade(0);X.save();X.globalAlpha=a;
   gbox(942,588,294,72,14,.58,.4);
   brackets(942,588,294,72,12,mn?rose:CY,2);
   X.save();X.beginPath();X.roundRect(942,588,294,72,14);X.clip();
   box(942,656,294*(1-left/2.4),4,mn?rose:CY);X.restore();
   words(962,608,'NEXT MODE',14,'#8ad4ff','left');
   if(mn)mincho(962,636,'連打',24,WH);
   else{{
     words(962,636,titles[next[1]].replace(' + SPACE',''),22,WH,'left');
     let hx=1214;
     for(let e of head(next[0]).reverse()){{
       if(e.m==1){{rr(hx-76,608,76,34,7,'#ffffffe8','#090d16',1.2);words(hx-38,626,'SPACE',20,DK);hx-=86}}
       else if(isTrace(e)){{arrow(hx-14,625,18,e.j,dirColors[e.j],WH,3);hx-=48}}
       else{{let kk=e.m==4?(e.j==1?1:2):e.j;neonNote(hx-36,606,38,38,8,keyColors[kk],'DFJK'[kk],24,false,kk);hx-=46}}
     }}
   }}
   X.restore();shade(1);
 }}

 // Bottom Clear Gauge
 words(44,672,Math.floor(gauge*100)+'%',28,gauge>=.8?'#8ad4ff':WH,'left');
 words(1024,696,'CLEAR 80%',13,gauge>=.8?'#ff9d96':'#ffffff88','center');
 shade(0)
 box(0,712,1280,8,'#ffffff1c');
 {{
   let gg=X.createLinearGradient(0,0,1280,0);
   if(gauge>=.8){{gg.addColorStop(0,'#4db8ff');gg.addColorStop(.8,'#ff5d52');gg.addColorStop(1,'#ffd23f')}}
   else{{gg.addColorStop(0,'#4db8ff');gg.addColorStop(1,'#a7e0ff')}}
   box(0,712,1280*gauge,8,gg);
   if(gauge>0){{X.save();X.shadowColor=gauge>=.8?rose:CY;X.shadowBlur=12;box(1280*gauge-4,711,6,10,WH);X.restore()}}
 }}
 box(1023,705,2,15,WH)

 // Pause Modal
 if(paused){{
   box(0,0,1280,720,'#05081080');
   gbox(420,256,440,192,20,.72,.45);
   brackets(420,256,440,192,18,CY,2.5);
   X.save();X.shadowColor='#4db8ff99';X.shadowBlur=18;
   words(640,322,'PAUSED',62,WH);X.restore();
   words(640,388,'P 再開   ·   R リトライ   ·   Esc メニュー',18,'#cde2f7');
 }}
}}
"""

COUNTDOWN_OLD = "if(t<0&&!paused)words(640,300,String(Math.ceil(-t/.4)),70,white)"
COUNTDOWN_NEW = """if(t<0&&!paused){let n=Math.ceil(-t/.4),fr=((-t/.4)%1+1)%1;X.save();gdisc(640,350,86,.6,.45);X.shadowColor='#4db8ff';X.shadowBlur=18;arc(640,350,74,null,'#4db8ff',5,-pi/2,-pi/2+2*pi*fr);words(640,354,String(n),84,WH);X.restore()}"""

with open(SRC, "r", encoding="utf-8") as f:
    html = f.read()

# Add viewport meta if missing
if 'name=viewport' not in html and 'name="viewport"' not in html:
    html = html.replace("<meta charset=utf-8>", '<meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">', 1)

# 1. Replace CSS after @font-face
s1 = html.index("*{box-sizing:border-box}")
e1 = html.index("</style><main>")
html = html[:s1] + NEW_CSS + html[e1:]

# 2. Replace Menu HTML
s2 = html.index("<section id=menu>")
e2 = html.index("</section></main>") + len("</section></main>")
html = html[:s2] + NEW_MENU_HTML + html[e2:]

# 3. Replace Canvas rendering section
s3 = html.index("// ===== すりガラスのUI：映像をぼかして透かし、細い白線と文字だけで組む =====")
e3 = html.index("function advance(t){")
html = html[:s3] + NEW_RENDER_JS + html[e3:]

# 4. Upgrade countdown in draw()
assert COUNTDOWN_OLD in html, "Countdown anchor not found!"
html = html.replace(COUNTDOWN_OLD, COUNTDOWN_NEW, 1)

with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Successfully built {OUT} ({len(html):,} chars)")
