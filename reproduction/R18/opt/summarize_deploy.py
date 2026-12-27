"""Deployment and diagnostic checks. Grouped paired bootstrap, no model inputs needed."""
from summarize import np,pd,Path,argparse,DATASETS
METHODS=['D6','D24','P6','switch11']
SELECTORS=['score','nearest','exact']
def summarize(root):
    a=pd.read_csv(root/'group_deploy.csv',float_precision='round_trip')
    ref=pd.read_csv(root/'group_opt.csv',float_precision='round_trip')
    keys=['dataset','fold','seed','group','N']
    left=a.loc[a.selector=='exact'].set_index(keys).sort_index()
    right=ref.set_index(keys).sort_index()
    assert left.index.equals(right.index)
    np.testing.assert_allclose(left[METHODS],right[METHODS],rtol=1e-8,atol=1e-8)
    summaries=[]; changes=[]; ratios=[]; ade_by_policy={}
    for selector in SELECTORS:
        B=[]; R=[]; rows=[]; ratio=[]
        for i,name in enumerate(DATASETS):
            g=a.loc[(a.selector==selector)&(a.dataset==name)]
            assert (g.groupby('group').size()==3).all()
            G=g.groupby('group',sort=True).mean(numeric_only=True)
            n=len(G)
            counts=np.random.default_rng(180000+i).multinomial(n,np.full(n,1/n),size=20000)
            z=G.sum()
            common=dict(dataset=name,selector=selector,groups=n,N=int(z.N),FDE=z.FDE/z.N)
            for met,den in [('', 'N'),('_velocity','N'),('_turn','cnt'),('_speed','N')]:
                suffix=met.lstrip('_') or 'ADE'
                total=G[den].to_numpy()
                num=G[[m+met for m in METHODS]].to_numpy()
                val=num.sum(axis=0)/total.sum()
                draws=(counts@num)/(counts@total)[:,None]
                summaries.append(dict(**common,metric=suffix,**dict(zip(METHODS,val))))
                for m in ['D6','D24','P6']:
                    j=METHODS.index(m)
                    rows.append(dict(**common,metric=suffix,contrast=m+'-switch11',delta=val[j]-val[-1]))
                    B.append(draws[:,j]-draws[:,-1])
                    if suffix=='ADE' and m=='D6':
                        ade_by_policy[name,selector]=val[j]-val[-1],B[-1]
            for seed in [42,43,44]:
                s=g.loc[g.seed==seed].sort_values('group')
                np.testing.assert_array_equal(s.group,G.index)
                r=100*(s.switch11.sum()/s.D24.sum()-1)
                R.append(100*((counts@s.switch11.to_numpy())/(counts@s.D24.to_numpy())-1))
                ratio.append(dict(dataset=name,selector=selector,seed=seed,delta=r))
        for data,rep in [(rows,B),(ratio,R)]:
            b=np.column_stack(rep)
            est=np.array([row['delta'] for row in data])
            sd=b.std(0,ddof=1)
            critical=np.quantile((abs(b-est)/sd).max(1),.95)
            for i,row in enumerate(data):
                row.update(sim_lo=est[i]-critical*sd[i],sim_hi=est[i]+critical*sd[i],
                           critical=critical,se=sd[i],family=len(data),draws=len(b))
        changes.extend(rows)
        ratios.extend(ratio)
    for label,rows in [('summary',summaries),('contrasts',changes),('width',ratios)]:
        t=pd.DataFrame(rows)
        t.to_csv(root/('deploy_'+label+'.csv'),index=False)
        print(t.loc[t.selector=='score'].round(5).to_string(index=False))
    ratio0=pd.read_csv(root/'switch_intervals.csv')
    ratio=pd.DataFrame(ratios)
    np.testing.assert_allclose(ratio.loc[ratio.selector=='exact',['sim_lo','sim_hi']],ratio0[['sim_lo','sim_hi']])
    # Joint policy comparisons reuse the exact same draws.
    policies=[]; pooled=[]
    for name in DATASETS:
        for selector in SELECTORS+['exact-score','nearest-score','exact-nearest']:
            parts=selector.split('-')
            d,b=ade_by_policy[name,parts[0]]
            if len(parts)==2:
                d0,b0=ade_by_policy[name,parts[1]]
                d,b=d-d0,b-b0
            policies.append(dict(dataset=name,arm=selector,D6_minus_switch_cm=d))
            pooled.append(b)
    mat=np.column_stack(pooled)
    se=mat.std(axis=0,ddof=1)
    vals=np.array([r['D6_minus_switch_cm'] for r in policies])
    cr=np.quantile((abs(mat-vals)/se).max(axis=1),.95)
    for i,r in enumerate(policies):
        r.update(sim_lo=vals[i]-cr*se[i],sim_hi=vals[i]+cr*se[i],critical=cr,se=se[i],
            family=len(policies),draws=len(mat))
    pd.DataFrame(policies).to_csv(root/'switch_policies.csv',index=False)
    print('Exact-end checks passed')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    summarize(parser.parse_args().out)
