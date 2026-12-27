"""NC15 exact-endpoint intervention. See README.md. No writing to the raw inputs."""
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import argparse, copy, csv, hashlib, itertools, sys, time
from multiprocessing import get_context
from pathlib import Path
import numpy as np
import torch

DATASETS=('station','solo','spain','japan')
SEEDS=(42,43,44)
METHODS=('D6','D24','P6','switch11','D6more','P6more','D24more','project44')
OUT=Path(__file__).resolve().parent

def init(root):
    global ROOT, Net, hist, raw, digest, Q
    ROOT=Path(root)
    sys.path.insert(0,str(ROOT/'NC9/model'))
    from net import Net, hist, raw, digest
    t=np.arange(1,12)[:,None]/12
    Q=torch.tensor(np.sqrt(2/12)*np.sin(np.pi*t*np.arange(1,12)),dtype=torch.float32)

def setwidth(net,d):
    net.Q=Q.clone()
    net.Q[:,d//2-1:]=0
    return net

def transform(x,y):
    R,F,H=hist(x,1)
    g=y[:,-1]
    fg=((g-x[:,-1])[:,None]@R)[:,0]
    X=raw(*(torch.tensor(v,dtype=torch.float32) for v in (F,H,fg)))
    local=torch.tensor((y-x[:,-1:])@R,dtype=torch.float32)
    Y=local[:,:11]-torch.arange(1,12,dtype=torch.float32)[None,:,None]/12*local[:,-1:]
    line=x[:,-1:]+np.arange(1,12)[None,:,None]/12*(g[:,None]-x[:,-1:])
    return X,Y,R,line-y[:,:-1]

def state(net):
    opt=torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.0003)
    sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,22,eta_min=.00008)
    return net,opt,sch

def train(joint,data,epochs):
    n,opt,sch=joint; X,Y=data[:2]
    for ids in epochs:
        for b in ids.split(128):
            opt.zero_grad(set_to_none=True)
            r=n(X[b])-Y[b]
            loss=torch.sqrt((r*r).sum(-1)+1e-8).mean()
            loss.backward();opt.step()
        sch.step()
    return n

@torch.inference_mode()
def evaluate(n,data):
    X,Y,R,e=data
    a=torch.cat([n(x) for x in X.split(1024)])
    train_loss=100*torch.sqrt(((a-Y)**2).sum(-1)+1e-8).double().mean().item()
    ade=100*np.linalg.norm(e+a.numpy()@R.swapaxes(1,2),axis=-1).sum(1)/12
    return train_loss,ade

def hash_order(ids):
    return hashlib.sha256(b''.join(i.numpy().tobytes() for i in ids)).hexdigest()

def job(item):
    name,k,s=item
    tic=time.monotonic()
    with np.load(ROOT/'NC15/inputs'/f'{name}.npz') as a:
        train_idx=a['fold']!=k
        block=a['block']
        assert not set(block[train_idx])&set(block[~train_idx])
        tr,te=[transform(a['x'][idx],a['y'][idx]) for idx in (train_idx,~train_idx)]
    size=len(tr[0])
    gen=torch.Generator().manual_seed(64000+s)
    ids=[torch.randperm(size,generator=gen) for _ in range(44)]
    weights={}
    for d in [6,24]:
        f=ROOT/'NC15/weights'/f'{name}_{k}_{d}_{s}.pt'
        w=torch.load(f,map_location='cpu',weights_only=True)
        assert w['order']==hash_order(ids[:22]) and w['n']==size and w['bs']==128
        assert w['init']==digest(Net('E',s))
        weights[d]=w
    # Reproduce the original first 22 epochs; branch at epoch 11 with
    # optimizer and learning-rate state preserved.
    joint=state(setwidth(Net('E',s),24))
    train(joint,tr,ids[:11])
    short=copy.deepcopy(joint)
    assert short[1].param_groups[0]['params'][0] is next(short[0].parameters())
    assert short[2].optimizer is short[1]
    setwidth(short[0],6)
    switch=train(short,tr,ids[11:22])
    full=train(joint,tr,ids[11:22])
    direct=train(state(setwidth(Net('E',s),6)),tr,ids[:22])
    audit=dict(dataset=name,fold=k,seed=s,n_train=size,n_test=len(te[0]),
        steps22=22*((size+127)//128),order22=hash_order(ids[:22]),order_next22=hash_order(ids[22:]))
    for d,n in [(6,direct),(24,full)]:
        w=weights[d]
        audit['matched'+str(d)]=int(digest(n)==w['final'])
        audit['max_param_change'+str(d)]=max((v-w['net'][key]).abs().max().item() for key,v in n.state_dict().items())
        # For continuations use the actual checkpoint, even if platform rounding differs.
        n.load_state_dict(w['net'])
        assert digest(n)==w['final']
    p=setwidth(copy.deepcopy(full),6)
    extended=[train(state(copy.deepcopy(n)),tr,ids[22:]) for n in (direct,p,full)]
    nets=[direct,full,p,switch,*extended,setwidth(copy.deepcopy(extended[-1]),6)]
    scores={}; rows=[]
    for method,n in zip(METHODS,nets,strict=True):
        l,a=evaluate(n,tr)
        _,b=evaluate(n,te)
        scores[method]=b
        rows.append(dict(dataset=name,fold=k,seed=s,method=method,train_loss=l,
                         train_ADE=a.mean(),test_ADE=b.mean(),digest=digest(n)))
    ref_file=ROOT/'NC15/scores'/f'{name}_main_benchmark.npz'
    if ref_file.exists():
        with np.load(ref_file) as ar: ref=ar['err']
        for method,j,m in [('D6',1,2),('D24',1,5),('P6',0,2)]:
            dif=np.abs(scores[method]-100*ref[j,m,SEEDS.index(s),~train_idx])
            audit['max_err_cm_'+method]=dif.max()
            assert dif.max()<.001
    testblock=block[~train_idx]
    groups=[]
    for g in np.unique(testblock):
        idx=testblock==g
        groups.append(dict(dataset=name,fold=k,seed=s,group=g,N=idx.sum(),
                           **{key:a[idx].sum() for key,a in scores.items()}))
    print(name,k,s,'matched',audit['matched6'],audit['matched24'],'sec',round(time.monotonic()-tic,1),flush=True)
    return rows,groups,[audit]

def save(dst,rows):
    with dst.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader(); w.writerows(rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path,help='Contains NC9 and NC15 from NC15_Repro.zip')
    parser.add_argument('--jobs',type=int,default=2)
    parser.add_argument('--out',type=Path,default=OUT)
    args=parser.parse_args()
    jobs=list(itertools.product(DATASETS,[0,1],SEEDS))
    with get_context('spawn').Pool(args.jobs,initializer=init,initargs=(args.root.resolve(),)) as pool:
        output=pool.map(job,jobs,chunksize=1)
    args.out.mkdir(exist_ok=True,parents=True)
    for filename,lists in zip(['fold_opt','group_opt','audit_opt'],zip(*output),strict=True):
        save(args.out/(filename+'.csv'),sum(lists,[]))
