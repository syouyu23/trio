import numpy as np,librosa,sys
D=sys.argv[1]; sr=22050; hop=110
def ld(n): return librosa.resample(np.load(f'{D}/{n}.npy'),orig_sr=44100,target_sr=sr)
st={n:ld(n) for n in('drums','bass','other','vocals')}
def onset(y,lo,hi):
    M=np.abs(librosa.stft(y,n_fft=1024,hop_length=hop,center=True)); f=librosa.fft_frequencies(sr=sr,n_fft=1024)
    M=np.log1p(30*M[(f>=lo)&(f<hi)]/ (np.percentile(M,99.5)+1e-9)); d=np.maximum(0,M[:,3:]-M[:,:-3]).mean(0); return np.r_[0,0,d,0]
F=dict(kick=onset(st['drums'],30,130),snare=onset(st['drums'],180,2500),hat=onset(st['drums'],6000,11000),
 bass=onset(st['bass'],40,1500),mel=onset(st['other'],250,6000),vox=onset(st['vocals'],200,7000))
for k in F: F[k]=F[k]/np.percentile(F[k],98)
fr=sr/hop
P=60/148; N=int(173/P)
# 拍の位置：ドラム主体で8拍ごとの位相→なめらかに
g=F['kick']+.7*F['snare']+.3*F['hat']+.3*F['mel']
of=np.arange(-.07,.05,.0025); W=[]
for i in range(0,N,4):
    k=np.arange(max(0,i-6),min(N,i+7),.5); W.append([g[np.clip(np.round((.2+o+k*P)*fr).astype(int),0,len(g)-1)].mean() for o in of])
W=np.array(W); C=W[0].copy(); B=[]
pen=(np.subtract.outer(np.arange(len(of)),np.arange(len(of))))**2*.02
for w in W[1:]:
    q=C[None]-pen; b=q.argmax(1); B.append(b); C=w+q.max(1)
path=[C.argmax()]
for b in B[::-1]: path.append(b[path[-1]])
ph=of[np.array(path[::-1])]
print('phase',(ph*1000).round().astype(int).tolist())
slip=np.interp(np.arange(N),np.arange(len(ph))*4,ph); beat=.2+np.arange(N)*P+slip
s16=np.interp(np.arange(N*4)/4,np.arange(N),beat)
R={}
for k,v in F.items():
    idx=np.round(s16*fr).astype(int); w=4  # ±20ms
    R[k]=np.array([v[max(0,i-w):i+w+1].max() if i<len(v) else 0 for i in idx])
# ピッチ（歌・メロディ）
f0,vf,_=librosa.pyin(st['vocals'],fmin=80,fmax=900,sr=sr,hop_length=220,frame_length=2048)
pv=np.array([np.nanmedian(np.r_[np.nan,librosa.hz_to_midi(f0[int((t+.03)*100.2):int((t+.11)*100.2)+1])]) if t<172 else np.nan for t in s16])
cq=np.abs(librosa.cqt(st['other'],sr=sr,hop_length=256,fmin=librosa.note_to_hz('C4'),n_bins=36))
pm=np.array([cq[:,int((t+.02)*86.1):int((t+.09)*86.1)+1].mean(1).argmax() if t<172 else 0 for t in s16])
np.savez(f'{D}/feat.npz',s16=s16,beat=beat,pv=pv,pm=pm,**R)
ch=' .-=+*#%@'
def bar(a): return ''.join(ch[int(min(8,x*5))] for x in a)
print('小節 秒   | kick | snare | hat | vox | mel | bass')
for b in range(-1,N//4-1):
    i=(2+4*b)*4
    if i<0: i0=0
    else: i0=i
    print(f'{b:3d} {s16[i0]:6.2f}',*['|'+bar(R[k][i0:i0+16]) for k in('kick','snare','hat','vox','mel','bass')],round(float(np.sqrt(np.mean(st["vocals"][int(s16[i0]*sr):int(s16[min(len(s16)-1,i0+16)]*sr)]**2))),3))
