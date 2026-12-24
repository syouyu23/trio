// 合流前の自動チェック（追加インストール不要）: node tools/check.cjs
// 素材の抜けを調べ、3曲×2難易度を仮の画面の上で正しいキー／無入力で最後まで判定させる
const fs=require('fs'),path=require('path'),vm=require('vm'),root=path.join(__dirname,'..')
let bad=0;const ng=s=>{bad++;console.log('NG',s)}
const html=fs.readFileSync(path.join(root,'src.html'),'utf8').replace(/@@([\w.-]+)@@/g,(_,n)=>{
  if(n.endsWith('.json'))return fs.readFileSync(path.join(root,'charts',n),'utf8')
  if(!['assets/small','assets'].some(d=>fs.existsSync(path.join(root,d,n))))ng('素材がない: '+n)
  return ''})
const any=()=>{const store={};return new Proxy(function(){},{
  get:(_,k)=>k in store?store[k]:k===Symbol.toPrimitive?()=>0:k==='then'?undefined:k===Symbol.iterator?function*(){}:store[k]=any(),
  set:(_,k,v)=>{store[k]=v;return true},apply:()=>any(),construct:()=>any()})}
const base={console,Math,JSON,performance,setTimeout:()=>0,clearTimeout(){},requestAnimationFrame:()=>0,atob:()=>'',innerWidth:1280,innerHeight:720}
const els={},ids=[...html.matchAll(/\bid="?([A-Za-z]\w*)/g)].map(m=>m[1])
for(const i of ids)els[i]=any()
const doc=any();doc.fonts={ready:{then(){}}};doc.querySelector=s=>els[s.slice(1)]||any();doc.getElementById=i=>els[i]||any()
const ctx=vm.createContext({...base,...els,document:doc,Image:any(),AudioContext:any(),addEventListener(){}})
ctx.window=ctx
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1])
try{scripts.forEach((s,i)=>vm.runInContext(s,ctx,{filename:'src.html script '+(i+1)}))}
catch(e){console.log(e.stack.split('\n').slice(0,4).join('\n'));ng('起動時エラー');process.exit(1)}
const result=vm.runInContext(`(()=>{const out=[];let T=0;clock=()=>T;fxVol=0;ac=new AudioContext();bank=[];bus={}
for(let s=0;s<SONGS.length;s++)for(const l of [0,1]){run=false;busy=false;selectSong(s);choose(l)
 for(const mode of ['通常キー','WASD','無入力']){
  chart.forEach(e=>{e.ok=e.done=e.holding=e.broken=false;e.n=e.tick=0;delete e.fin});gauge=total=chain=points=high=0
  autoplay=false;run=true;paused=false;const ev=[]
  for(const e of chart){if(e.m==5){for(let i=0;i<e.goal;i++)ev.push([e.t+i*e.d/(e.goal+1),1,'f']);continue}
   const k=mode=='WASD'&&isTrace(e)?['a','s','w','d'][e.j]:keyOf(e);ev.push([e.t,1,k]);if(e.d)ev.push([e.t+e.d,0,k])}
  ev.sort((a,b)=>a[0]-b[0]);if(mode!='無入力')for(const [t,d,k] of ev){T=t;d?judge(k,performance.now()):release(k)}
  const n=chart.filter(e=>e.m!=5),h=n.filter(e=>e.d),r=chart.filter(e=>e.m==5)
  out.push({name:SONGS[s].name+(l?' HARD ':' NORMAL ')+mode,mode,n:n.length,ok:n.filter(e=>e.ok).length,h:h.length,hok:h.filter(e=>e.fin!=null).length,r:r.length,rok:r.filter(e=>e.n>=e.goal).length})}}
return out})()`,ctx)
for(const r of result){const pass=r.n>0&&(r.mode=='無入力'?!r.ok&&!r.hok&&!r.rok:r.ok==r.n&&r.hok==r.h&&r.rok==r.r)
  console.log(pass?'OK':'NG',r.name,`ノーツ${r.ok}/${r.n} 長押し${r.hok}/${r.h} 連打${r.rok}/${r.r}`);if(!pass)bad++}
console.log(bad?`失敗 ${bad}件`:'すべてOK（見た目と音は別にブラウザで確認すること）');process.exit(bad?1:0)
