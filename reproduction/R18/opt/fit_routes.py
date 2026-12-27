"""Gradient routing controls on NC15. Run after fit_opt.py, same arguments."""
import fit_opt as base
from fit_opt import (np,torch,Path,sys,csv,itertools,time,argparse,copy,get_context,DATASETS,
                     SEEDS,OUT,setwidth,state,transform,evaluate,hash_order,save)
from torch.nn.functional import linear

def step_loss(n,x,y,route):
    layer=n.net[-1]
    hidden=n.net[:-1](x)
    coefficients=layer(hidden)
    def L(coef,Q):
        r=Q@coef.reshape(-1,11,2)-y
        return torch.sqrt((r*r).sum(-1)+1e-8).mean()
    if route=='C10':
        # Forward residual contains all modes; the high rows learn but their
        # contribution to the shared layers is blocked.
        detached=linear(hidden.detach(),layer.weight,layer.bias)
        assert torch.equal(coefficients,detached)
        return L(torch.cat([coefficients[:,:4],detached[:,4:]],dim=1),base.Q)
    if route=='C01':
        # Retained rows receive the narrow-residual gradient. High rows and
        # their shared-feature branch receive the full-residual gradient.
        low_loss=L(coefficients,n.Q)
        high_loss=L(torch.cat([coefficients[:,:4].detach(),coefficients[:,4:]],dim=1),base.Q)
        return low_loss+high_loss
    raise ValueError(route)

def run_model(s,route,tr,ids):
    n,opt,sch=state(setwidth(base.Net('E',s),6))
    X,Y=tr[:2]
    for b in ids:
        for idx in b.split(128):
            opt.zero_grad(set_to_none=True)
            step_loss(n,X[idx],Y[idx],route).backward()
            opt.step()
        sch.step()
    return n

def job(item):
    name,k,s=item
    tic=time.monotonic()
    with np.load(base.ROOT/'NC15/inputs'/f'{name}.npz') as a:
        ix=a['fold']!=k; block=a['block']
        assert not set(block[ix])&set(block[~ix])
        tr,te=[transform(a['x'][idx],a['y'][idx]) for idx in (ix,~ix)]
    gen=torch.Generator().manual_seed(64000+s)
    ids=[torch.randperm(len(tr[0]),generator=gen) for _ in range(22)]
    w=torch.load(base.ROOT/'NC15/weights'/f'{name}_{k}_24_{s}.pt',map_location='cpu',weights_only=True)
    assert hash_order(ids)==w['order']
    assert w['init']==base.digest(base.Net('E',s))
    rows=[];scores={}
    for method in ('C10','C01'):
        n=run_model(s,method,tr,ids)
        loss,a=evaluate(n,tr)
        _,b=evaluate(n,te)
        rows.append(dict(dataset=name,fold=k,seed=s,method=method,train_loss=loss,
                         train_ADE=a.mean(),test_ADE=b.mean(),digest=base.digest(n)))
        scores[method]=b
    groups=[]
    for g in np.unique(block[~ix]):
        idx=block[~ix]==g
        groups.append(dict(dataset=name,fold=k,seed=s,group=g,N=idx.sum(),
                           **{m:a[idx].sum() for m,a in scores.items()}))
    print(name,k,s,round(time.monotonic()-tic,1),flush=True)
    return rows,groups

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path,help='Contains NC9 and NC15 from NC15_Repro.zip')
    parser.add_argument('--jobs',type=int,default=2)
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    jobs=list(itertools.product(DATASETS,[0,1],SEEDS))
    with get_context('spawn').Pool(args.jobs,initializer=base.init,initargs=(args.root.resolve(),)) as pool:
        output=pool.map(job,jobs,chunksize=1)
    args.out.mkdir(exist_ok=True,parents=True)
    for filename,lists in zip(['fold_routes','group_routes'],zip(*output),strict=True):
        save(args.out/(filename+'.csv'),sum(lists,[]))
