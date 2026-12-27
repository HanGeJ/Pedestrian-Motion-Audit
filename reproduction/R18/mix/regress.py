"""Centered-cost regression sensitivity for hard routing, fitted after Pick13 collapse.
Run 'python -B mix/regress.py' or 'python -B mix/regress.py --groups'.
"""
import gates
from gates import ROOT,HERE,SEEDS,DOMAINS,ARMS
import numpy as np,pandas as pd
import itertools, argparse, hashlib
from multiprocessing import get_context


def fit_cost(x,y,s,ref):
    X,R=gates.features(x,y[:,-1])
    P=gates.paths(x,y[:,-1])
    # Subtracting the same per-example scalar from all conditional targets
    # preserves argmin E[cost_j | X]. This removes the otherwise shared cost.
    cost=np.linalg.norm(P[:,:,:-1]-y[:,None,:-1],axis=-1).mean(-1)
    target=fit.T(cost-cost.mean(1,keepdims=True))
    model=gates.gate_models(s)[0]
    direct=fit.make(24,s)
    for a,b in zip(list(model.parameters())[:-2],list(direct.net.parameters())[:-2]):
        assert torch.equal(a,b)
    assert fit.digest(direct)==ref['init'] and len(x)==ref['n'] and ref['bs']==128
    opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.0003)
    sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,22,eta_min=.00008)
    stream=torch.Generator().manual_seed(64000+s)
    checksum=hashlib.sha256()
    for _ in range(22):
        ids=torch.randperm(len(X),generator=stream)
        checksum.update(ids.numpy().tobytes())
        for b in ids.split(128):
            opt.zero_grad(set_to_none=True)
            loss=(model(X[b])-target[b]).square().mean()
            loss.backward()
            opt.step()
        sch.step()
    assert checksum.hexdigest()==ref['order']
    return model


def job(t):
    name,k,s=t
    x,y,f,b=fit.inp(name)
    with np.load(fit.key(name,k,-1,s).with_suffix('.npz')) as z:
        tr,ev=z['tr'],z['ev']
        assert np.array_equal(tr,np.flatnonzero(f!=k)) and np.array_equal(ev,np.flatnonzero(f==k))
        assert set(b[tr]).isdisjoint(b[ev])
        pick=z['p'].argmax(1)
        proposal=z['g'][np.arange(len(ev)),pick]
    ref=torch.load(fit.DATA/'weights'/f'{name}_{k}_24_{s}.pt',map_location='cpu',weights_only=True)
    model=fit_cost(x[tr],y[tr],s,ref)
    rows=[]
    with torch.no_grad():
        for arm,g in zip(ARMS,[y[ev,-1],proposal]):
            X,_=gates.features(x[ev],g)
            cost=model(X).numpy()
            assert np.isfinite(cost).all()
            index=cost.argmin(-1)
            p=gates.paths(x[ev],g)[np.arange(len(ev)),index]
            assert np.array_equal(p[:,-1],g)
            ade=np.linalg.norm(p-y[ev],axis=-1).mean(1)*100
            rows.append(pd.DataFrame(dict(domain=name,fold=k,seed=s,arm=arm,row=ev,group=b[ev],
                candidate=pick if arm=='primary' else -1,selected=np.array(gates.NAMES)[index],Cost13=ade)))
    print('Fitted cost regression',name,k,s,flush=True)
    return pd.concat(rows,ignore_index=True)


def aggregate(rows):
    reference=pd.read_csv(HERE/'rows.csv.gz',float_precision='round_trip')
    keys=['domain','fold','seed','row','group','arm','candidate']
    data=reference.merge(rows,on=keys,validate='one_to_one')
    assert len(data)==len(reference)==len(rows)==21573*3*2
    r=data.groupby(['domain','arm','group','row'],as_index=False)[['Cost13','D24','Pick13']].mean()
    r['N']=1
    groups=r.groupby(['domain','arm','group'],as_index=False)[['N','Cost13','D24','Pick13']].sum()
    freq=data.groupby(['domain','arm','selected'],as_index=False).size()
    freq['share']=freq['size']/freq.groupby(['domain','arm'])['size'].transform('sum')
    return groups,freq


def summary(groups):
    rows=[]
    draws=[]
    for i,n in enumerate(DOMAINS):
        a=groups[(groups.domain==n)&(groups.arm=='exact')].sort_values('group')
        g=len(a)
        W=np.random.default_rng(817621+i).multinomial(g,np.full(g,1./g),size=20000)
        W=W/(W@a.N.to_numpy())[:,None]
        for arm in ARMS:
            b=groups[(groups.domain==n)&(groups.arm==arm)].sort_values('group')
            assert np.array_equal(a.group,b.group) and np.array_equal(a.N,b.N)
            for comp in ('D24','Pick13'):
                delta=(b.Cost13-b[comp]).to_numpy()
                draws.append(W@delta)
                rows.append(dict(domain=n,arm=arm,comparison=comp,N=b.N.sum(),groups=g,unit='cm',
                                Cost13=b.Cost13.sum()/b.N.sum(),ref=b[comp].sum()/b.N.sum(),
                                delta=delta.sum()/b.N.sum()))
    out=pd.DataFrame(rows)
    draws=np.stack(draws,axis=1)
    se=draws.std(0,ddof=1)
    critical=np.quantile(np.max(abs(draws-out.delta.to_numpy())/se,axis=1),.95)
    out['SE']=se
    out['critical16']=critical
    out['simlo']=out.delta-critical*se
    out['simhi']=out.delta+critical*se
    return out


def check(a,b):
    pd.testing.assert_frame_equal(a,b,check_dtype=False,check_exact=False,atol=1.e-8,rtol=1.e-10)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--rows',action='store_true')
    ap.add_argument('--groups',action='store_true')
    args=ap.parse_args()
    if args.groups or args.rows:
        groups=pd.read_csv(HERE/'cost_groups.csv',float_precision='round_trip')
        if args.rows:
            g,freq=aggregate(pd.read_csv(HERE/'cost_rows.csv.gz',float_precision='round_trip'))
            check(g,groups)
            check(freq,pd.read_csv(HERE/'cost_frequency.csv'))
        out=summary(groups)
        check(out,pd.read_csv(HERE/'cost_summary.csv'))
        print('Cost sensitivity replay passed.')
    else:
        import fit
        from fit import torch
        import expanded
        gates.torch=fit.torch
        gates.nn=fit.nn
        gates.fit=fit
        gates.NAMES=expanded.NAMES
        gates.paths=expanded.paths
        tasks=list(itertools.product(DOMAINS,[0,1],SEEDS))
        with get_context('fork').Pool(2) as pool:
            rows=pd.concat(list(pool.imap(job,tasks,chunksize=1)),ignore_index=True)
        groups,freq=aggregate(rows)
        out=summary(groups)
        rows.to_csv(HERE/'cost_rows.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        groups.to_csv(HERE/'cost_groups.csv',index=False)
        freq.to_csv(HERE/'cost_frequency.csv',index=False)
        out.to_csv(HERE/'cost_summary.csv',index=False)
    print(out[['domain','arm','comparison','Cost13','ref','delta','simlo','simhi']].round(3).to_string(index=False))
