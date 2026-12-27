"""Replay staged training, score the same frozen endpoints as D24, P6 and D6."""
import fit_opt as base
from fit_opt import (np,torch,Path,sys,csv,itertools,time,argparse,copy,get_context,DATASETS,
                     SEEDS,OUT,setwidth,state,transform,evaluate,hash_order,save,train)
METHODS=('D6','D24','P6','switch11')

@torch.no_grad()
def predict(x,g,n):
    R,F,H=base.hist(x,1)
    fg=((g-x[:,-1])[:,None]@R)[:,0]
    X=base.raw(*(torch.tensor(v,dtype=torch.float32) for v in (F,H,fg)))
    pr=x[:,-1:]+np.arange(1,13)[None,:,None]/12*(g[:,None]-x[:,-1:])
    pr[:,:11]+=torch.cat([n(a) for a in X.split(1024)]).numpy()@R.transpose(0,2,1)
    pr[:,-1]=g
    return pr

def norm(x):return np.linalg.norm(x,axis=-1)

def probes(x,p,v,A):
    w=A@np.concatenate([x[:,-1:],p],axis=1)
    speed=norm(v); ps=norm(w)
    def change(t):return np.diff(np.arctan2(t[...,1],t[...,0]),axis=-1)
    err=np.abs((change(w)-change(v)+np.pi)%(2*np.pi)-np.pi)*180/np.pi
    err[np.minimum(ps[:,1:],ps[:,:-1])<1e-8]=180
    keep=np.minimum(speed[:,1:],speed[:,:-1])>=.30
    return dict(turn=(err*keep).sum(1),cnt=keep.sum(1),speed=np.abs(ps-speed).mean(1)*100,
                velocity=norm(w-v).mean(1)*100)

def job(params):
    name,k,s,folder=params
    tic=time.monotonic()
    with np.load(base.ROOT/'NC15/inputs'/f'{name}.npz') as a:
        ix=a['fold']!=k; block=a['block']
        assert not set(block[ix])&set(block[~ix])
        tr=transform(a['x'][ix],a['y'][ix])
        x=a['x'][~ix]; y=a['y'][~ix]
    with np.load(folder/f'{name}_{k}_-1_{s}.npz') as a:
        assert np.array_equal(a['ev'],np.flatnonzero(~ix))
        assert np.array_equal(a['tr'],np.flatnonzero(ix))
        g,p=a['g'],a['p']
    gen=torch.Generator().manual_seed(64000+s)
    ids=[torch.randperm(len(tr[0]),generator=gen) for _ in range(22)]
    networks={}
    for d in [6,24]:
        w=torch.load(base.ROOT/'NC15/weights'/f'{name}_{k}_{d}_{s}.pt',map_location='cpu',weights_only=True)
        assert hash_order(ids)==w['order']
        assert w['init']==base.digest(base.Net('E',s))
        model=setwidth(base.Net('E',s),d);model.load_state_dict(w['net'])
        assert w['final']==base.digest(model)
        networks['D'+str(d)]=model
    networks['P6']=setwidth(copy.deepcopy(networks['D24']),6)
    joint=state(setwidth(base.Net('E',s),24))
    train(joint,tr,ids[:11])
    setwidth(joint[0],6)
    networks['switch11']=train(joint,tr,ids[11:])
    rows=[]
    j=np.arange(len(x))
    goals={'score':g[j,p.argmax(1)],'nearest':g[j,norm(g-y[:,None,-1]).argmin(1)],'exact':y[:,-1]}
    with np.load(base.ROOT/'probe'/f'{name}.npz') as probe:
        v,A=probe['v'][~ix],probe['A']
    for key,goal in goals.items():
        values={'FDE':100*norm(goal-y[:,-1])}
        for method,n in networks.items():
            pr=predict(x,goal,n)
            assert np.array_equal(pr[:,-1],goal)
            values[method]=100*norm(pr-y).mean(1)
            pro=probes(x,pr,v,A)
            for var,t in pro.items():
                if var!='cnt':
                    values[method+'_'+var]=t
            values['cnt']=pro['cnt']
        for group in np.unique(block[~ix]):
            idx=block[~ix]==group
            rows.append(dict(dataset=name,fold=k,seed=s,group=group,N=idx.sum(),selector=key,
                             **{m:arr[idx].sum() for m,arr in values.items()}))
    print(name,k,s,round(time.monotonic()-tic,1),flush=True)
    return rows,base.digest(networks['switch11'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path,help='Contains NC9, NC15 and probe')
    parser.add_argument('--banks',type=Path,default=OUT.parent/'frozen')
    parser.add_argument('--jobs',type=int,default=2)
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    jobs=list(itertools.product(DATASETS,[0,1],SEEDS,[args.banks.resolve()]))
    with get_context('spawn').Pool(args.jobs,initializer=base.init,initargs=(args.root.resolve(),)) as pool:
        output=pool.map(job,jobs,chunksize=1)
    args.out.mkdir(exist_ok=True,parents=True)
    with (args.out/'fold_opt.csv').open(newline='') as f:
        ref={(a['dataset'],int(a['fold']),int(a['seed'])):a['digest'] for a in csv.DictReader(f)
             if a['method']=='switch11'}
    assert all(ref[job[:3]]==d for job,(_,d) in zip(jobs,output,strict=True))
    save(args.out/'group_deploy.csv',sum([r for r,_ in output],[]))
