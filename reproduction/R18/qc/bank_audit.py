"""Independent replay of every inner/outer bank with the eight input points only.
Run after scripts/fit.py. Uses the frozen *.pt/*.npz files.
"""
from input_audit import Path,HERE,DOMAINS,norm,np,torch,save,hashlib,argparse

def history_only(x,net):
    # Independent forward pass. No target coordinates, source IDs or group labels.
    centered=x-x[:,-1:]
    delta=np.diff(centered,axis=1)
    mean3=-centered[:,-4]/3.
    h=np.where((norm(mean3)<1e-5)[:,None],-centered[:,0]/7.,mean3)
    h=np.where((norm(h)>1e-5)[:,None],h/np.maximum(norm(h)[:,None],1e-5),[1.,0.])
    r=np.stack((h,h[:,::-1]*[-1.,1.]),axis=2)
    vr=delta@r
    u=(mean3[:,None]@r)[:,0]
    feat=np.column_stack(((vr-u[:,None]).reshape(len(x),14)/.12,u/.35,vr.mean(1)/.35,
                          norm(vr).std(1)/.12,norm(u)/.35))
    def forward(weights):
        z=torch.tensor(np.clip(feat,-15.,15.),dtype=torch.float32)
        for k in (0,2,4):
            z=torch.nn.functional.linear(z,weights[f"{k}.weight"],weights[f"{k}.bias"])
            if k!=4:
                z=torch.nn.functional.silu(z)
        return z
    g=forward(net["E"]).view(-1,20,2).numpy()+12.*u.astype(np.float32)[:,None]
    p=forward(net["C"]).softmax(dim=1).numpy()
    world=x[:,-1:]+g@r.transpose(0,2,1)
    return world,p

def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()

def run(root,out):
    rows=[]
    for idx,n in enumerate(DOMAINS):
        with np.load(root/"data"/"NC15"/"inputs"/(n+".npz")) as q:
            # No reference positions loaded.
            x,b,f=q["x"],q["block"],q["fold"]
        for k in (0,1):
            inner=np.random.default_rng(812+2*idx+k).permutation(np.unique(b[f!=k]))
            for seed in (42,43,44):
                seen=np.zeros(len(x),dtype=int)
                for i in (-1,0,1):
                    path=root/"frozen"/f"{n}_{k}_{i}_{seed}"
                    network=torch.load(path.with_suffix(".pt"),weights_only=True,map_location="cpu")
                    with np.load(path.with_suffix(".npz")) as z:
                        tr,ev,g,p=(z[key]for key in ("tr","ev","g","p"))
                    trblocks,evblocks=set(b[tr]),set(b[ev])
                    assert not (trblocks & evblocks)
                    if i>=0:
                        assert not ((trblocks|evblocks)&set(b[f==k]))
                        assert evblocks==set(inner[i::2])
                        expected_test=(f!=k)&np.isin(b,inner[i::2])
                        expected_train=(f!=k)&~expected_test
                        seen[ev]+=1
                    else:
                        expected_train,expected_test=f!=k,f==k
                        for d in (6,24):
                            old=torch.load(root/"data"/"NC15"/"weights"/f"{n}_{k}_{d}_{seed}.pt",
                                           map_location="cpu",weights_only=True)
                            assert all(torch.equal(network[f"D{d}"][name],a) for name,a in old['net'].items())
                    np.testing.assert_array_equal(tr,np.flatnonzero(expected_train))
                    np.testing.assert_array_equal(ev,np.flatnonzero(expected_test))
                    h,r=history_only(x[ev],network)
                    assert h.shape==(len(ev),20,2) and r.shape==(len(ev),20)
                    np.testing.assert_allclose(h,g,atol=2e-5,rtol=0)
                    np.testing.assert_allclose(r,p,atol=2e-6,rtol=0)
                    assert np.all((0<=r)&(r<=1))
                    np.testing.assert_allclose(r.sum(1),1.,atol=1.e-6,rtol=0)
                    np.testing.assert_array_equal(p.argmax(1),r.argmax(1))
                    rows.append(dict(dataset=n,outer=k,inner=i,seed=seed,nfit=len(tr),n_eval=len(ev),
                                     fit_groups=len(trblocks),eval_groups=len(evblocks),
                                     shared_groups=len(trblocks&evblocks),max_goal_abs_m=np.max(abs(h-g)),
                                     max_prob_abs=np.max(abs(p-r)),top1_changed=np.sum(p.argmax(1)!=r.argmax(1)),
                                     top1_distinct_indices=len(np.unique(r.argmax(1))),
                                     mean_top1_score=r.max(1).mean(),fit_index_sha=sha(tr),eval_index_sha=sha(ev),
                                     goal_sha=sha(g),score_sha=sha(p)))
                np.testing.assert_array_equal(seen,(f!=k).astype(int))
    assert len(rows)==72
    out.mkdir(exist_ok=True,parents=True)
    save(out/"banks_checked.csv",rows)
    print("Checked",len(rows),"banks, max goal (m)",max(r["max_goal_abs_m"] for r in rows),
          "max probability",max(r["max_prob_abs"] for r in rows))
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=HERE.parent)
    ap.add_argument("--out",type=Path,default=HERE)
    opts=ap.parse_args()
    run(opts.root,opts.out)
