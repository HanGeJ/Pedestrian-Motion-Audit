"""Grouped paired bootstrap for NC15 exact-endpoint optimizer interventions."""
from pathlib import Path
import argparse, os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
import pandas as pd

DATASETS=('station','solo','spain','japan')
METHODS=('D6','D24','P6','switch11','D6more','P6more','D24more','project44','C10','C01')
# Order fixed for paired window-wise differences, positive favors second model
PAIRS=[('D6','P6'),('P6','D24'),('D6','switch11'),('switch11','P6'),('switch11','D24'),
       ('D6more','P6more'),('D6more','project44'),('P6more','project44'),('project44','D24more'),
       ('D6','D6more'),('P6','P6more'),('D6','C10'),('C10','P6'),('D6','C01'),('C01','P6'),('C10','C01')]

def summarize(root):
    def read(stem):
        return pd.read_csv(root/(stem+'.csv'),float_precision='round_trip')
    f=pd.concat([read('fold_opt'),read('fold_routes')],ignore_index=True)
    a=read('audit_opt')
    assert a.matched6.eq(1).all() and a.matched24.eq(1).all()
    g=read('group_opt').merge(read('group_routes'),on=['dataset','fold','seed','group','N'],validate='1:1')
    groups=['dataset','fold','seed']
    check=g.groupby(groups,sort=False)[['N',*METHODS]].sum()
    assert len(check)==24
    for row in f.itertuples():
        fg=check.loc[row.dataset,row.fold,row.seed]
        assert abs(row.test_ADE-fg[row.method]/fg.N)<1e-10
    ratio_records=[]; ratio_boot=[]
    summary=[]; intervals=[]; replicates=[]; screens=[]
    for i,name in enumerate(DATASETS):
        original=G=g.loc[g.dataset==name]
        folds=f.loc[f.dataset==name]
        per_seed=G.groupby('seed')[['N',*METHODS]].sum()
        for m in METHODS:
            ref='D24more' if m in ('D6more','P6more','project44','D24more') else 'D24'
            ratios=100*(per_seed[m]/per_seed[ref]-1)
            screens.append(dict(dataset=name,method=m,reference=ref,**{'pct'+str(k):r for k,r in ratios.items()},
                point_pass=int((ratios<1).all())))
        assert G.groupby('group').fold.nunique().eq(1).all()
        assert G.groupby('group').size().eq(3).all() and G.groupby('group').N.nunique().eq(1).all()
        G=G.groupby('group',sort=True)[['N',*METHODS]].mean()
        n=len(G); N=int(G.N.sum())
        W=np.random.default_rng(180000+i).multinomial(n,np.full(n,1/n),size=20000)
        W=W/(W@G.N.to_numpy())[:,None]
        # Separate simultaneous 12-ratio family for the staged head.
        for seed in [42,43,44]:
            row_seed=original.loc[original.seed==seed].sort_values("group")
            np.testing.assert_array_equal(row_seed.group,G.index)
            ratio=100*(row_seed.switch11.sum()/row_seed.D24.sum()-1)
            rep=100*((W@row_seed.switch11.to_numpy())/(W@row_seed.D24.to_numpy())-1)
            ratio_boot.append(rep)
            ratio_records.append(dict(dataset=name,seed=seed,switch_pct=ratio))
        row=dict(dataset=name,groups=n,N=N)
        stats=G.sum()/N
        summary.append(dict(**row,**{m:stats[m] for m in METHODS}))
        for m1,m2 in PAIRS:
            first=folds.loc[folds.method==m1].set_index(['fold','seed']).sort_index()
            second=folds.loc[folds.method==m2].set_index(['fold','seed']).sort_index()
            delta=first[['train_loss','train_ADE','test_ADE']]-second[['train_loss','train_ADE','test_ADE']]
            assert len(delta)==6
            p=(G[m1]-G[m2]).to_numpy()
            intervals.append(dict(**row,contrast=m1+'-'+m2,delta_cm=p.sum()/N,
                                  n_fold_seed_second_lower=int((delta.test_ADE>0).sum()),
                                  n_fold_seed_second_lower_all=int((delta>0).all(axis=1).sum()),
                                  train_loss_diff_cm=delta.train_loss.mean(),
                                  train_ADE_diff_cm=delta.train_ADE.mean()))
            replicates.append(W@p)
    vals=np.array([r['delta_cm'] for r in intervals])
    b=np.column_stack(replicates)
    se=b.std(0,ddof=1)
    assert se.min()>0
    cr=np.quantile((abs(b-vals)/se).max(1),.95)
    for i,row in enumerate(intervals):
        d=vals[i]; s=se[i]
        row.update(sim_lo=d-cr*s,sim_hi=d+cr*s,critical=cr,se=s,family=len(vals),draws=len(b))
    tab=pd.DataFrame(summary); ci=pd.DataFrame(intervals)
    tab.to_csv(root/'opt_summary.csv',index=False); ci.to_csv(root/'opt_intervals.csv',index=False)
    pd.DataFrame(screens).to_csv(root/'opt_width.csv',index=False)
    ratio_reps=np.column_stack(ratio_boot)
    ratio_sd=ratio_reps.std(axis=0,ddof=1)
    d=pd.DataFrame(ratio_records)
    ratio_critical=np.quantile((abs(ratio_reps-d.switch_pct.to_numpy())/ratio_sd).max(1),.95)
    d['sim_lo']=d.switch_pct-ratio_critical*ratio_sd
    d['sim_hi']=d.switch_pct+ratio_critical*ratio_sd
    d['critical']=ratio_critical
    d['se']=ratio_sd
    d['family']=len(d)
    d['draws']=len(ratio_reps)
    d.to_csv(root/'switch_intervals.csv',index=False)
    print(tab.round(4).to_string(index=False))
    for name in DATASETS:
        print(name)
        print(ci.loc[ci.dataset==name,['contrast','delta_cm','sim_lo','sim_hi','n_fold_seed_second_lower','n_fold_seed_second_lower_all']].round(4).to_string(index=False))
    print('All paired checks passed.')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    summarize(parser.parse_args().out)
