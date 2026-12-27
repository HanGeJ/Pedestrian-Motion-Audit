"""Recompute split diagnostics and the recorded-goal controls on four stored cohorts.

From the replication package, run python -B qc/input_audit.py.
For the full set of integrity checks, add --archive PATH_CONTAINING_NC15.
"""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"
from pathlib import Path
import numpy as np
import torch
import hashlib
import csv
import sys
import argparse
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"scripts"))
from rules9 import KEYS, curves
torch.set_num_threads(1)
DOMAINS = ["station","solo","spain","japan"]

def save(path, rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

def seqkeys(z, span):
    a=np.lib.stride_tricks.sliding_window_view(z,span,axis=1).reshape(-1,2*span)
    a=np.ascontiguousarray(a+0.)  # canonicalize negative zero
    return set(a.view(f"V{a.dtype.itemsize*2*span}").flatten().tolist())

def norm(a):
    return np.linalg.norm(a,axis=-1)

def independent_replay(x,g,net,d):
    # No future interior coordinates enter this computation.
    v=np.diff(x,axis=1)
    mean3=(x[:,-1]-x[:,-4])/3
    h=np.where((norm(mean3)<1e-5)[:,None],(x[:,-1]-x[:,0])/7,mean3)
    h=np.where((norm(h)>1e-5)[:,None],h/np.maximum(norm(h)[:,None],1e-5),[1.,0.])
    r=np.stack((h,h[:,::-1]*[-1.,1.]),axis=2)
    vr=v@r
    u=(mean3[:,None]@r)[:,0]
    q=((g-x[:,-1])[:,None]@r)[:,0]
    e=q-12*u
    base=np.column_stack(((vr-u[:,None]).reshape(len(x),14)/.12,u/.35,vr.mean(1)/.35,
                          norm(vr).std(1)/.12,norm(u)/.35))
    feat=np.column_stack((base,q/4,e/1.5,norm(q)/4,norm(e)/1.5))
    a=torch.tensor(np.clip(feat,-15,15),dtype=torch.float32)
    for j in (0,2,4,6):
        a=a @ net[f"net.{j}.weight"].T+net[f"net.{j}.bias"]
        if j<6:
            a=a*torch.sigmoid(a)
    m=d//2-1
    t=np.arange(1,12,dtype=float)[:,None]/12.
    basis=np.sqrt(1./6)*np.sin(np.pi*t*np.arange(1,m+1))
    off=(basis @ a.numpy().reshape(-1,11,2)[:,:m])@r.transpose(0,2,1)
    curve=x[:,-1:]+(g[:,None]-x[:,-1:])*t+off
    return np.concatenate((curve,g[:,None]),axis=1)

def run(root,archive,out):
    qc=[]; control=[]; all_block=[]
    reference={row["dataset"]:row for row in csv.DictReader((HERE/"nc15_reference.csv").open())}
    for name in DOMAINS:
        path=root/"NC15"/"inputs"/(name+".npz")
        with np.load(path) as q:
            assert set(q.files)=={"x","y","fold","block"}
            x,y,f,b=(q[key]for key in ("x","y","fold","block"))
        n=len(x)
        assert x.shape==(n,8,2) and y.shape==(n,12,2) and f.shape==b.shape==(n,)
        assert np.isfinite(x).all() and np.isfinite(y).all()
        assert set(f)=={0,1} and not set(b[f==0]) & set(b[f==1])
        if archive:
            with np.load(archive/"NC15"/"history_inputs"/(name+".npz")) as h:
                for key,v in zip(("x","y","fold","block"),(x,y,f,b)):
                    np.testing.assert_array_equal(h[key],v)
            with np.load(archive/"NC15"/"scores"/(name+"_main_benchmark.npz")) as z:
                np.testing.assert_array_equal(z["group"],b)
                oldrule,olderr=z["rule"],z["err"]
        z=np.concatenate((x,y),axis=1)
        speed=norm(np.diff(z,axis=1))/.4
        items=dict(dataset=name,n=n,groups=len(set(b)),n0=int(sum(f==0)),n1=int(sum(f==1)),
                   groups0=len(set(b[f==0])),groups1=len(set(b[f==1])),
                   common_groups=len(set(b[f==0])&set(b[f==1])),
                   repeated_history=n-len(seqkeys(x,8)),repeated_future=n-len(seqkeys(y,12)),
                   repeated_full=n-len(seqkeys(z,20)),
                   common_shifted_5=len(seqkeys(z[f==0],5)&seqkeys(z[f==1],5)),
                   common_shifted_8=len(seqkeys(z[f==0],8)&seqkeys(z[f==1],8)),
                   median_speed_mps=np.median(speed),p95_speed_mps=np.quantile(speed,.95),
                   max_speed_mps=np.max(speed),windows_peak_above_4_mps=int(sum(speed.max(1)>4)),
                   median_boundary_speed_mps=np.median(speed[:,7]),
                   median_cv_fde_m=np.median(norm(y[:,-1]-x[:,-1]-4*(x[:,-1]-x[:,-4]))),
                   cache_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        qc.append(items)
        assert items["cache_sha256"]==reference[name]["cache_sha256"]
        for k in sorted(set(b)):
            a=f[b==k]
            assert len(set(a))==1
            all_block.append(dict(dataset=name,group=k,outer_test_fold=a[0],n=len(a)))
        p=curves(x,y[:,None,-1],1.)
        assert all(np.array_equal(tr[:,0,-1],y[:,-1]) for tr in p.values())
        rule=np.column_stack([norm(p[key][:,0]-y).mean(1) for key in KEYS])
        if archive:
            np.testing.assert_allclose(rule,oldrule[:7].T,atol=1.e-10,rtol=0.)
        model=np.zeros((n,3,2))
        picked=np.zeros(n)
        for k in (0,1):
            test=f==k
            idx=np.argmin(rule[~test].mean(0))
            picked[test]=rule[test,idx]
            assert KEYS[idx]==reference[name][f"R{k}"]
            for si,seed in enumerate((42,43,44)):
                stamps=[]
                for jj,d in enumerate((6,24)):
                    filename=f"{name}_{k}_{d}_{seed}.pt"
                    ck=torch.load(root/"NC15"/"weights"/filename,weights_only=True,map_location="cpu")
                    assert ck["n"]==np.sum(~test) and ck["bs"]==128
                    net=ck["net"]
                    digest=hashlib.sha256(b"".join(a.numpy().tobytes() for a in net.values())).hexdigest()
                    assert digest==ck["final"]
                    stamps.append((ck["init"],ck["order"]))
                    pp=independent_replay(x[test],y[test,-1],net,d)
                    np.testing.assert_array_equal(pp[:,-1],y[test,-1])
                    model[test,si,jj]=norm(pp-y[test]).mean(1)
                assert stamps[0]==stamps[1]
            control.append(dict(dataset=name,test_fold=k,train_n=int((~test).sum()),
                                test_n=int(test.sum()),R=KEYS[idx],test_R_cm=100*picked[test].mean(),
                                test_D6_cm=100*model[test,:,0].mean(),
                                test_D24_cm=100*model[test,:,1].mean()))
        if archive:
            np.testing.assert_allclose(picked,oldrule[7],atol=1.e-10,rtol=0.)
            for jj,j in enumerate((2,5)):
                gap=np.max(abs(model[:,:,jj]-olderr[1,j].T))
                print(name, "max absolute error (m) D"+str((6,24)[jj]),gap)
                assert gap < 1.e-5
        np.testing.assert_allclose(100*np.array([picked.mean(),model[:,:,0].mean(),model[:,:,1].mean()]),
                                   [float(reference[name][t])for t in ("R_cm","D6_cm","D24_cm")],rtol=0,atol=.0001)
    assert sum(r["n"] for r in qc)==21573
    out.mkdir(exist_ok=True,parents=True)
    save(out/"input_qc.csv",qc)
    save(out/"control_replay.csv",control)
    save(out/"block_ledger.csv",all_block)
    print("Verified 21573 windows, 290 groups, 8 outer tests and 48 old-weight replays.")
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=HERE.parent/"data")
    ap.add_argument("--archive",type=Path)
    ap.add_argument("--out",type=Path,default=HERE)
    args=ap.parse_args()
    run(args.root,args.archive,args.out)
