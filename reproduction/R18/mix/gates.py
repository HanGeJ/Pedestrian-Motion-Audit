"""Exploratory observable selector/mixtures after opening the 13-rule hull test.
Run python -B mix/gates.py after scripts/fit.py, or use --groups for a fast replay.
"""
from pathlib import Path
import os, sys, itertools, hashlib, argparse
from multiprocessing import get_context
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd

DOMAINS=('station','solo','spain','japan')
SEEDS=(42,43,44)
GATES=('Pick13','Mix13','Step13')
METRICS=('FDE','D24',*GATES)
ARMS=('exact','primary')


def gate_models(s):
    nets=[]
    for tag in GATES:
        torch.manual_seed(s)
        m=nn.Sequential(nn.Linear(26,64),nn.SiLU(),nn.Linear(64,64),nn.SiLU(),
                        nn.Linear(64,64),nn.SiLU(),nn.Linear(64,13*11 if tag=='Step13' else 13))
        nn.init.zeros_(m[-1].weight)
        nn.init.zeros_(m[-1].bias)
        nets.append(m)
    return nets


def features(x,g):
    R,F,H=fit.hist(x,1.)
    X=fit.raw(fit.T(F),fit.T(H),fit.T(((g-x[:,-1])[:,None]@R)[:,0]))
    return X,R


def train(x,y,s,verify):
    g=y[:,-1]
    X,R=features(x,g)
    p=paths(x,g)[:,:,:-1]
    # Subtract the common target in physical coordinates before taking the norm.
    # A convex sum of these residuals is the mixed position minus the target.
    errs=fit.T(p-y[:,None,:-1]).permute(0,2,1,3).contiguous()
    costs=torch.sqrt((errs*errs).sum(-1)+1.e-8).mean(1)
    nets=gate_models(s)
    direct=fit.make(24,s)
    for model in nets:
        for a,b in zip(list(model.parameters())[:-2],list(direct.net.parameters())[:-2]):
            assert torch.equal(a,b)
    assert fit.digest(direct)==verify['init'] and len(x)==verify['n'] and verify['bs']==128
    opts=[torch.optim.AdamW(m.parameters(),lr=.003,weight_decay=.0003)for m in nets]
    sch=[torch.optim.lr_scheduler.CosineAnnealingLR(o,22,eta_min=.00008)for o in opts]
    stream=torch.Generator().manual_seed(64000+s)
    checksum=hashlib.sha256()
    for _ in range(22):
        ids=torch.randperm(len(X),generator=stream)
        checksum.update(ids.numpy().tobytes())
        for b in ids.split(128):
            xb=X[b]
            eb=errs[b]
            for i,(net,opt) in enumerate(zip(nets,opts)):
                opt.zero_grad(set_to_none=True)
                w=net(xb).reshape(len(xb),-1,13).softmax(-1)
                if i==0:
                    loss=(w[:,0]*costs[b]).sum(-1).mean()
                else:
                    delta=(w[:,:,:,None]*eb).sum(2)
                    loss=torch.sqrt((delta*delta).sum(-1)+1.e-8).mean()
                loss.backward()
                opt.step()
        for scheduler in sch:
            scheduler.step()
    assert checksum.hexdigest()==verify['order']
    return nets


def predict(x,g,nets,D24):
    """Uses the selected coordinate only, no true intervening coordinates."""
    with torch.no_grad():
        X,R=features(x,g)
        u=np.arange(1,12)[None,:,None]/12
        line=x[:,-1:]+u*(g[:,None]-x[:,-1:])
        full=np.concatenate([line+D24(X).numpy()@R.transpose(0,2,1),g[:,None]],axis=1)
        solutions=[full]
        p=paths(x,g)
        for i,m in enumerate(nets):
            w=m(X).reshape(len(x),-1,13).softmax(-1).numpy().astype('d')
            w/=w.sum(-1,keepdims=True)
            if i==0:
                index=w[:,0].argmax(-1)
                pred=p[np.arange(len(x)),index]
            else:
                mix=(w[...,None]*p[:,:,:-1].swapaxes(1,2)).sum(2)
                pred=np.concatenate([mix,g[:,None]],axis=1)
            solutions.append(pred)
    assert all(np.isfinite(a).all() and np.array_equal(a[:,-1],g) for a in solutions)
    return solutions,index


def job(t):
    name,k,s=t
    x,y,f,block=fit.inp(name)
    fz=fit.key(name,k,-1,s)
    with np.load(fz.with_suffix('.npz')) as z:
        tr,ev=z['tr'],z['ev']
        assert np.array_equal(tr,np.flatnonzero(f!=k)) and np.array_equal(ev,np.flatnonzero(f==k))
        assert set(block[tr]).isdisjoint(block[ev])
        pick=z['p'].argmax(1)
        proposal=z['g'][np.arange(len(ev)),pick]
    ref=torch.load(fit.DATA/'weights'/f'{name}_{k}_24_{s}.pt',map_location='cpu',weights_only=True)
    D24=fit.make(24,s)
    D24.load_state_dict(ref['net'])
    assert fit.digest(D24)==ref['final']
    nets=train(x[tr],y[tr],s,ref)
    rows=[]
    for arm,g in zip(ARMS,[y[ev,-1],proposal]):
        paths_out,index=predict(x[ev],g,nets,D24)
        vals=[np.linalg.norm(g-y[ev,-1],axis=1)]
        vals.extend(np.linalg.norm(path-y[ev],axis=2).mean(1) for path in paths_out)
        rows.append(pd.DataFrame(dict(domain=name,fold=k,seed=s,arm=arm,row=ev,group=block[ev],
                                     candidate=pick if arm=='primary' else -1,rule=np.asarray(NAMES)[index],
                                     **{m:v*100 for m,v in zip(METRICS,vals)})))
    print('Done',name,k,s,flush=True)
    return pd.concat(rows,ignore_index=True)


def aggregate(rows):
    a=rows.groupby(['domain','row','arm'],sort=False)
    assert len(a)==21573*2 and a.size().eq(3).all() and a.seed.nunique().eq(3).all()
    assert a.group.nunique().eq(1).all()
    out=rows.groupby(['domain','arm','group','row'],as_index=False)[list(METRICS)].mean()
    out['N']=1
    return out.groupby(['domain','arm','group'],as_index=False)[['N',*METRICS]].sum()


def summary(groups):
    rows=[]
    draws=[]
    for i,name in enumerate(DOMAINS):
        a=groups[(groups.domain==name)&(groups.arm=='exact')].sort_values('group')
        n=a.N.sum();g=len(a)
        W=np.random.default_rng(817621+i).multinomial(g,np.full(g,1./g),size=20000)
        W=W/(W@a.N.to_numpy())[:,None]
        for arm in ARMS:
            b=groups[(groups.domain==name)&(groups.arm==arm)].sort_values('group')
            assert np.array_equal(a.N,b.N) and np.array_equal(a.group,b.group)
            for gate in GATES:
                delta=b[gate].to_numpy()-b.D24.to_numpy()
                draws.append(W@delta)
                rows.append(dict(domain=name,arm=arm,method=gate,N=n,groups=g,unit='cm',FDE=b.FDE.sum()/n,
                                 D24=b.D24.sum()/n,ADE=b[gate].sum()/n,minus_D24=delta.sum()/n))
    out=pd.DataFrame(rows)
    BS=np.stack(draws,axis=1)
    se=BS.std(0,ddof=1)
    critical=np.quantile(np.max(np.abs(BS-out.minus_D24.to_numpy())/se,axis=1),.95)
    out['SE']=se
    out['critical24']=critical
    out['simlo']=out.minus_D24-critical*se
    out['simhi']=out.minus_D24+critical*se
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--groups',action='store_true',help='Recompute from aggregate data and check saved intervals')
    parser.add_argument('--rows',action='store_true',help='Recompute and check using the individual records')
    args=parser.parse_args()
    if args.groups or args.rows:
        groups=pd.read_csv(HERE/'groups.csv',float_precision='round_trip')
        if args.rows:
            test=aggregate(pd.read_csv(HERE/'rows.csv.gz',float_precision='round_trip'))
            pd.testing.assert_frame_equal(groups,test,check_dtype=False,check_exact=False,atol=1e-8,rtol=1e-10)
        out=summary(groups)
        pd.testing.assert_frame_equal(pd.read_csv(HERE/'summary.csv'),out,
                                      check_dtype=False,check_exact=False,atol=1e-8,rtol=1e-10)
        print('Passed replay.')
    else:
        import fit
        from fit import torch,nn
        from expanded import paths,NAMES
        tasks=list(itertools.product(DOMAINS,[0,1],SEEDS))
        with get_context('fork').Pool(2) as pool:
            rows=pd.concat(list(pool.imap(job,tasks,chunksize=1)),ignore_index=True)
        groups=aggregate(rows)
        out=summary(groups)
        rows.to_csv(HERE/'rows.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        groups.to_csv(HERE/'groups.csv',index=False)
        out.to_csv(HERE/'summary.csv',index=False)
        rows.groupby(['domain','arm','seed'],as_index=False)[list(METRICS)].mean().to_csv(HERE/'by_seed.csv',index=False)
    print(out[['domain','arm','method','D24','ADE','minus_D24','simlo','simhi']].round(3).to_string(index=False))
