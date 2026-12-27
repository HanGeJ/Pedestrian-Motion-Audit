"""Freeze fold-specific endpoint banks and pathway fits. No test outcomes used for predictions."""
import os
for s in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[s]='1'
import numpy as np,sys,itertools,hashlib,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'NC15'; SAVE=ROOT/'frozen'
sys.path.insert(0,str(ROOT/'data'/'NC9'/'model'))
from net import hist,raw,Net,digest,torch,nn
from multiprocessing import get_context
names=['station','solo','spain','japan']
seeds=[42,43,44]
def inp(n):
 a=np.load(DATA/'inputs'/(n+'.npz'))
 return tuple(a[t].astype('d' if t in ['x','y'] else 'i') for t in ['x','y','fold','block'])
def split(n,k,i):
 _,_,f,b=inp(n)
 if i<0:tr=f!=k;ev=~tr
 else:
  a=np.unique(b[f!=k]); v=np.random.default_rng(812+2*names.index(n)+k).permutation(a)[i::2]
  ev=(f!=k)&np.isin(b,v);tr=(f!=k)&~ev
  assert not set(b[tr|ev])&set(b[f==k])
 assert not set(b[tr])&set(b[ev]) and tr.sum() and ev.sum()
 return np.where(tr)[0],np.where(ev)[0]
def T(x):return torch.as_tensor(x,dtype=torch.float32)
def norm(x):return torch.linalg.vector_norm(x,dim=-1)
def xy(x,y=None):
 R,F,H=hist(x,1.)
 if y is None:return R,T(F),T(H)
 return T(F),T(H),T((y-x[:,-1:])@R)
def mlp(s,w):
 torch.manual_seed(s+501)
 return nn.Sequential(nn.Linear(20,96),nn.SiLU(),nn.Linear(96,96),nn.SiLU(),nn.Linear(96,w))
def endpoint(x,y,s):
 F,H,Y=xy(x,y);F=F.clamp(-15,15)
 goal=Y[:,-1];E=mlp(s,40)
 # Anchor predicted offsets to CV. Varied initial endpoint heads reduce dead modes.
 with torch.no_grad():
  ang=torch.arange(20)*(2*np.pi/20)
  radii=torch.tensor([.3,1.,2.,4.,6.]).repeat_interleave(4)
  ang=ang*5+torch.arange(20)//4*.37
  E[-1].bias.copy_((radii[:,None]*torch.stack((ang.cos(),ang.sin()),1)).flatten())
 g=torch.Generator().manual_seed(s+803)
 for model,epochs in [(E,42),(mlp(300+s,20),24)]:
  opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.0003)
  sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.00008)
  if model is not E:
   C=model
   with torch.no_grad(): lab=norm(E(F).reshape(-1,20,2)+12*H[:,None]-goal[:,None]).argmin(1)
  for _ in range(epochs):
   for b in torch.randperm(len(F),generator=g).split(128):
    opt.zero_grad(set_to_none=True);z=model(F[b])
    if model is E:loss=norm(z.reshape(-1,20,2)+12*H[b,None]-goal[b,None]).min(1).values.mean()
    else:loss=nn.functional.cross_entropy(z,lab[b])
    loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),10);opt.step()
   sch.step()
 return E,C
@torch.no_grad()
def predict(x,E,C):
 R,F,H=xy(x);F=F.clamp(-15,15)
 g=x[:,-1:]+(E(F).view(-1,20,2)+H[:,None]*12).numpy()@R.transpose(0,2,1)
 p=C(F).softmax(1).numpy()
 assert np.isfinite(g).all()and np.max(abs(p.sum(1)-1))<1e-6
 return g,p
def make(d,s):
 z=Net('E',s)
 z.Q=T(np.sin(np.pi*(np.arange(1,12)[:,None]/12)*np.arange(1,12))/np.sqrt(6))
 z.Q[:,d//2-1:]=0
 return z
def decoder(x,y,s,d,jitter):
 F,H,Y=xy(x,y);z=make(d,s)
 # Identical full and compact training order. NC15 uses double for the local goal before cast.
 R=hist(x,1.)[0];g0=T((((y[:,-1]-x[:,-1])[:,None])@R)[:,0])
 opt=torch.optim.AdamW(z.parameters(),lr=.003,weight_decay=.0003)
 sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,22,eta_min=.00008)
 gen=torch.Generator().manual_seed(64000+s);j=torch.Generator().manual_seed(79221+s)
 for _ in range(22):
  g=g0
  if jitter:
   angle=torch.rand(len(F),generator=j)*(2*np.pi)
   r=2*torch.rand(len(F),generator=j)**1.5*(torch.rand(len(F),generator=j)>.35)
   g=g+torch.stack([r*torch.cos(angle),r*torch.sin(angle)],1)
  X=raw(F,H,g);A=Y[:,:11]-torch.arange(1,12,dtype=torch.float32)[None,:,None]/12*g[:,None]
  for b in torch.randperm(len(F),generator=gen).split(128):
   opt.zero_grad(set_to_none=True);v=z(X[b])-A[b];loss=torch.sqrt((v*v).sum(-1)+1e-8).mean()
   loss.backward();opt.step()
  sch.step()
 return z
def key(n,k,i,s):return SAVE/f'{n}_{k}_{i}_{s}'
def job(t):
 n,k,i,s=t;loc=key(*t);p=loc.with_suffix('.pt')
 if p.exists() and loc.with_suffix('.npz').exists():return
 x,y,f,b=inp(n);tr,ev=split(n,k,i)
 E,C=endpoint(x[tr],y[tr],s)
 g,probs=predict(x[ev],E,C)
 rec={'E':E.state_dict(),'C':C.state_dict()}
 for mode,d in itertools.product('DJ',[24,6]):
  tag=mode+str(d)
  if i<0 and mode=='D':
   a=torch.load(DATA/'weights'/f'{n}_{k}_{d}_{s}.pt',map_location='cpu',weights_only=True)
   z=make(d,s);z.load_state_dict(a['net']);assert digest(z)==a['final'] and a['n']==len(tr)
  else:z=decoder(x[tr],y[tr],s,d,mode=='J')
  rec[tag]=z.state_dict()
 np.savez_compressed(loc.with_suffix('.npz'),tr=tr,ev=ev,g=g,p=probs)
 tmp=loc.with_suffix('.tmp');torch.save(rec,tmp);tmp.replace(p)
 print(loc.name,len(tr),len(ev),flush=True)
def tasks():
 return list(itertools.product(names,[0,1],[-1,0,1],seeds))
if __name__=='__main__':
 SAVE.mkdir(exist_ok=True)
 with get_context('fork').Pool(int(os.getenv('NJ','4'))) as pool:list(pool.imap_unordered(job,tasks()))
 print('Complete',len(tasks()))
