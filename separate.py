import torch,numpy as np,scipy.io.wavfile as w
from demucs.pretrained import get_model
from demucs.apply import apply_model
sr,x=w.read('noz.wav'); x=torch.tensor(x.T.astype('f')/32768)
m=get_model('htdemucs').eval(); r=x.mean(0); 
with torch.no_grad(): o=apply_model(m,((x-r.mean())/r.std())[None],device='cpu',split=True,overlap=.1,shifts=0,progress=False)[0]
o=(o*r.std()+r.mean()).cpu().numpy()
for n,y in zip(m.sources,o): np.save(n+'.npy',y.mean(0)); print(n,y.shape,float(np.sqrt((y**2).mean())))
