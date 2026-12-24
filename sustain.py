"""歌・シンセの「伸び」を16分ごとに測って feat に足す: python sustain.py <npyのフォルダ> charts/nozomi_feat.npz"""
import numpy as np,sys
D,f=sys.argv[1:]; z=dict(np.load(f)); s=z['s16']
for k,n in(('vr','vocals'),('mr','other')):
    y=np.load(f'{D}/{n}.npy')**2; c=np.r_[0,np.cumsum(y,dtype='f8')]
    a=np.clip(((s+.03)*44100).astype(int),0,len(y)); b=np.clip(((s+.095)*44100).astype(int),0,len(y))
    r=np.sqrt((c[b]-c[a])/np.maximum(1,b-a)); z[k]=r/np.percentile(r,95)
np.savez(f,**z)
