import numpy as np,json,subprocess,base64,re
from scipy.signal import find_peaks
from scipy.ndimage import uniform_filter1d
from pathlib import Path
import argparse
def scan(source):
 x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',str(source),'-ac','1','-ar','16000','-f','f32le','pipe:1'],stdout=subprocess.PIPE).stdout,'f')
 a=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,640)[::40]*np.hanning(640)))
 d=np.maximum(0,np.diff(np.log1p(a*3),n=1,axis=0))
 bands=[]
 for l,r in [(0,6),(6,60),(60,310)]:
  y=uniform_filter1d(d[:,l:r].mean(1),4)
  bands.append(y/(.35*np.mean(y)+uniform_filter1d(y,800)))
 b,m,h=bands
 f=.36*b+.32*m+.32*h
 p=find_peaks(f,distance=24,prominence=.38)[0]
 t=p/400+.016
 return t,f[p],b[p],m[p],h[p]
def make(t,f,b,m,h,bpm,first,nbeats):
 beat=60/bpm
 grid=first+beat*np.arange(nbeats)
 phase=[]
 for g in grid[::4]:
  r=(t-g+beat/4)%(beat/2)-beat/4
  w=np.maximum(0,1-abs(t-g)/(beat*10))*np.minimum(f,3)**2
  scores=[np.sum(w*np.exp(-((r-v)/.021)**2)) for v in np.arange(-.08,.081,.002)]
  phase.append(np.argmax(scores)*.002-.08)
 grid+=np.interp(np.arange(nbeats),np.arange(len(phase))*4,phase)
 print('phase ms',np.rint(np.array(phase)*1000).astype(int))
 out=[]
 for hard in [0,1]:
  notes=[]
  for sec,mode in enumerate(args.parts):
   seq=[[0,1,3,2,1,2,3,1],[1,2,0,3,2,1,0,2],[3,1,2,0,1,3,2,1]][sec%3]
   count=0
   for j in range(16):
    g=grid[16*sec+j]
    if j==15:continue
    for sub in range(4):
     if j==14 and sub:continue
     if sub%2 and (not hard or mode=='A' or j%4 not in (2,3) or sec==0):continue
     u=g+beat*sub/4
     if u>t[-1]-.35:continue
     dist=abs(t-u)
     q=np.argmax((f+.12*b+.1*h)*np.exp(-(dist/.036)**2))
     if dist[q]>.043 or f[q]<(.83 if not sub else 1.06):continue
     if sub==2 and (not hard and (f[q]<1.47 or j%4==0 or mode=='A' or sec==0) or hard and f[q]<1.14):continue
     if sub%2 and f[q]<1.58:continue
     at=round(float(t[q]+.008),4)
     if notes and at-notes[-1][0]<(.119 if hard else .215):continue
     if hard and sec in args.dual and mode!="A" and not sub and j%2==0:
      notes.append([at,0,1])
      if j%4==2:continue
     lane=seq[count%8] if mode=='K' else 0 if mode=='A' else (1 if b[q]>h[q]*.92 else 2)
     if mode=='D' and notes and notes[-1][2]==4 and at-notes[-1][0]<.21:lane=3-notes[-1][1]
     notes.append([at,lane,dict(K=0,A=1,D=4)[mode]])
     count+=1
  out.append(notes)
 return out,grid

if __name__=='__main__':
 parser=argparse.ArgumentParser(description='TRIO onset chart builder. Requires ffmpeg, numpy, scipy. Each part spans 16 beats. K keys, A roulette, D drum.')
 parser.add_argument('source',type=Path)
 parser.add_argument('out',type=Path,help='New JSON path')
 parser.add_argument('--bpm',type=float,required=True)
 parser.add_argument('--first',type=float,required=True,help='first beat in seconds')
 parser.add_argument('--parts',default='KDAKADAK')
 parser.add_argument('--dual',type=int,nargs='*',default=[5,7],help='zero-based HARD section indices')
 args=parser.parse_args()
 assert set(args.parts)<=set('KAD') and 60<=args.bpm<=210
 t,f,b,m,h=scan(args.source)
 assert t[-1]>=(16*len(args.parts)-2)*60/args.bpm+args.first
 a,grid=make(t,f,b,m,h,args.bpm,args.first,16*len(args.parts))
 for lev,notes in enumerate(a):
  for idx,(v,j,kind) in enumerate(notes):
   assert j in {0:range(4),1:[0],4:[1,2]}[kind]
   assert min(abs(t+.008-v))<.001
   if idx:
    prev=notes[idx-1]
    assert v-prev[0]>=.118 or (lev and v==prev[0] and prev[2]==1 and kind!=1)
  print('HARD' if lev else 'NORMAL',len(notes))
 with args.out.open('x') as dest:
  json.dump(dict(levels=a,beats=grid.tolist(),parts=args.parts,dual=args.dual),dest)
