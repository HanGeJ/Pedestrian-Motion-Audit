"""Matched endpoint-conditional path predictors. No test-time dependence on future paths."""
import os
for k in ('MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import numpy as np,torch
from torch import nn
import hashlib,time,json,sys
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
A=Path(__file__).resolve().parents[1]
P=A.parent/'NC7'/'data'
FOLDS='eth hotel univ zara1 zara2 sdd nsdd'.split()
EXCLUDED=set('coupa/video1 gates/video2 hyang/video0 hyang/video8 hyang/video13 little/video0 little/video1 nexus/video5 nexus/video6 quad/video1 quad/video3'.split())
def scale(f):return 30. if f.endswith('sdd') else 1.
def trainonly(f):
    a=np.load(P/('sdd' if f=='nsdd'else f)/'train.npz')
    sources=np.repeat(a['source_keys'],np.diff(a['offsets']))
    ok=~np.isin(sources,list(EXCLUDED)) if f=='nsdd'else np.ones(len(sources),bool)
    x,y=(a[k][ok].astype('float64')for k in ['x','y'])
    return x,y,np.unique(sources[ok]).tolist()
def hist(x,s):
    # Coordinates relative to the last observation, heading obtained from history only.
    u=(x-x[:,-1:])/s
    v=np.diff(u,axis=1);h=-u[:,-4]/3
    a=np.where((np.linalg.norm(h,axis=1)<1e-5)[:,None],-u[:,0]/7,h)
    r=np.linalg.norm(a,axis=1,keepdims=True);d=np.where(r>1e-5,a/np.maximum(r,1e-5),np.array([1.,0.]))
    rot=np.stack([d,np.stack([-d[:,1],d[:,0]],1)],2)
    v=v@rot;h=(h[:,None]@rot)[:,0];h7=v.mean(1)
    feat=np.column_stack(((v-h[:,None]).reshape(len(x),14)/.12,h/.35,h7/.35,np.linalg.norm(v,axis=-1).std(1)/.12,np.linalg.norm(h,axis=1)/.35))
    return rot,feat,h
def raw(feat,h,g):
    # g in the same local frame, [N,2].
    u=g-h*12
    return torch.cat([feat,g/4,u/1.5,torch.linalg.vector_norm(g,dim=1,keepdim=True)/4,torch.linalg.vector_norm(u,dim=1,keepdim=True)/1.5],dim=1).clamp(-15,15)
def basis(kind):
    t=np.arange(1,12,dtype=float)/12
    B=np.stack([t-t**2,t-t**3],1)
    q=np.linalg.qr(B,mode='complete')[0]
    if kind=='D':q[:,2:]=0.
    if kind=='Z':q=np.eye(11)
    return torch.tensor(q,dtype=torch.float32)
class Net(nn.Module):
    def __init__(self,k,seed):
        super().__init__()
        torch.manual_seed(seed)
        self.net=nn.Sequential(nn.Linear(26,64),nn.SiLU(),nn.Linear(64,64),nn.SiLU(),nn.Linear(64,64),nn.SiLU(),nn.Linear(64,22))
        nn.init.zeros_(self.net[-1].weight);nn.init.zeros_(self.net[-1].bias)
        self.Q=basis(k)
    def forward(self,a):
        return self.Q@self.net(a).reshape(-1,11,2)
def digest(net):
    return hashlib.sha256(b''.join(t.detach().numpy().tobytes() for t in net.parameters())).hexdigest()
def train(f,mode,seed,types,epochs=22):
    files={k:A/f'model/checkpoints/{f}_{mode}_{seed}_{k}.pt' for k in types}
    if all(p.exists()for p in files.values()):return
    x,y,src=trainonly(f);N=len(x)
    R,F,H=hist(x,scale(f));Y=(y-x[:,-1:])/scale(f)@R
    F,H,Y=[torch.tensor(t,dtype=torch.float32)for t in (F,H,Y)]
    del R,x,y
    t=torch.arange(1,12,dtype=torch.float32).view(1,11,1)/12
    nets=[Net(k,seed) for k in types]
    init=digest(nets[0]);assert all(digest(n)==init for n in nets)
    opts=[torch.optim.AdamW(n.parameters(),lr=.003,weight_decay=.0003) for n in nets]
    sch=[torch.optim.lr_scheduler.CosineAnnealingLR(o,epochs,eta_min=.00008) for o in opts]
    gen=torch.Generator().manual_seed(64000+seed)
    trace=[];start=time.time();check=hashlib.sha256()
    print('start',f,mode,seed,N,types,flush=True)
    for ep in range(epochs):
        z=np.zeros(len(nets));order=torch.randperm(N,generator=gen)
        check.update(order.numpy().tobytes())
        if mode=='mix':
            # Every training row gets a clean endpoint with probability .35, otherwise
            # a fresh isotropic radial perturbation in native coordinates.
            angle=torch.rand(N,generator=gen)*(2*np.pi)
            r=2.*torch.rand(N,generator=gen)**1.5
            r*=torch.rand(N,generator=gen)>.35
            g=Y[:,-1]+torch.stack([r*torch.cos(angle),r*torch.sin(angle)],1)
        elif mode=='true':g=Y[:,-1]
        else:raise ValueError(mode)
        check.update(g.numpy().tobytes())
        X=raw(F,H,g)
        target=Y[:,:11]-t*g[:,None]
        for ids in order.split(1024):
            a,b=X[ids],target[ids]
            for j,(net,opt)in enumerate(zip(nets,opts)):
                opt.zero_grad(set_to_none=True)
                res=net(a)-b
                loss=torch.sqrt((res*res).sum(-1)+1.e-8).mean()
                loss.backward();opt.step();z[j]+=loss.detach().item()*len(ids)
        for h in sch:h.step()
        trace.append((z/N).tolist())
        if ep in [0,6,13,epochs-1]:print('step',f,mode,seed,ep+1,z/N,round(time.time()-start,1),flush=True)
    assert np.isfinite(trace).all()
    for i,(k,net)in enumerate(zip(types,nets)):
        p=files[k];p.parent.mkdir(exist_ok=True,parents=True)
        m=dict(fold=f,regime=mode,seed=seed,init=init,training_stream=check.hexdigest(),N=N,epochs=epochs,source=src,type=k,final=digest(net),loss=[x[i]for x in trace])
        temp=p.with_suffix('.tmp')
        torch.save(dict(net=net.state_dict(),meta=m),temp)
        p.with_suffix('.json').write_text(json.dumps(m,indent=1))
        temp.replace(p)
if __name__=='__main__':
    for f in sys.argv[1:]:
        for mode in ['mix','true']:
            for seed in [42,43,44]:train(f,mode,seed,'DEZ' if seed==42 else 'DE')
