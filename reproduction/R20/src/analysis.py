"""R20 shared-endpoint analysis. Running this driver writes tables and repeats the archived interval procedure."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import pandas as pd,numpy as np
P=Path(__file__).resolve().parents[1];D=P/'data';E=P/'exact/scores';OUT=P/'tables';OUT.mkdir(exist_ok=True)
DOM=['station','solo','spain','japan']; SEEDS=[42,43,44]
MET=['speed','turn','vector','locked_ade','locked_fde']
def pack(f):
 with np.load(f,allow_pickle=False)as q:return dict(q)
def take(array,ids):
 a=np.argsort(array);j=a[np.searchsorted(array[a],ids)]; np.testing.assert_array_equal(array[j],ids);return j
ep=pack(D/'terrace.npz')
def start(n,k):
 t=pack(D/(n+'.npz'));j=np.arange(len(t['fold']))
 test=j[t['fold'][j]==k];val=j[t['fold'][j]!=k]
 assert not set(t['block'][test])&set(t['block'][val])
 return val,test,t['block'][test],np.arange(len(ep['window']))
def predictions(t,test,cam,method):
 ret=[]
 for prefix in ('','c0_','c1_'):
  pos=take(t['idx'],test)if not prefix else (cam)
  values={}
  for field in MET+['cnt']:
   a=t[prefix+field][pos]
   if a.ndim==2:a=a[:,method]
   assert a.ndim==1 and np.all(np.isfinite(a)),field
   values[field]=a
  ret.append(values)
 ret.insert(1,{x:(ret[1][x]+ret[2][x])/2. for x in ret[0]})
 return ret
def group(meta,blk,cam,a,b,shared=False):
 ret=[]
 for j,(l,r)in enumerate(zip(a,b)):
  if shared:np.testing.assert_array_equal(l['locked_fde'],r['locked_fde'])
  np.testing.assert_array_equal(l['cnt'],r['cnt'])
  w=np.ones(len(blk))if j==0 else 1./np.bincount(ep['window'][cam])[ep['window'][cam]]
  ids,iv=np.unique(blk if j==0 else ep['pid'][cam],return_inverse=True)
  def add(y):return np.bincount(iv,weights=w*y)
  row=dict(**meta,view=j,group=ids,N=add(1),cnt=add(l['cnt']))
  for x in MET:row['a_'+x]=add(l[x]);row['b_'+x]=add(r[x])
  ret.append(pd.DataFrame(row))
 return ret
def exact():
 decisions=[];groups=[];scores=[]
 for n in DOM:
  for k in range(2):
   val,test,bl,cam=start(n,k)
   load=lambda i,s:pack(E/f'{n}_{k}_{i}_{s}.npz')
   vs=[];tests=[]
   for s in SEEDS:
    x,y=load(0,s),load(1,s);t=load(-1,s)
    np.testing.assert_array_equal(np.sort(np.r_[x['idx'],y['idx']]),val)
    np.testing.assert_array_equal(np.sort(t['idx']),test)
    vs.extend([x,y]);tests.append(t)
   models=list(t['methods'].astype(str));assert len(models)==18
   assert all(list(u['methods'].astype(str))==models for u in vs+tests)
   mean=lambda q:np.concatenate([u[q]for u in vs]).mean(0)
   for tag,prefix in [('common18',''),('index18','locked_')]:
    meta=dict(menu=tag,domain=n,fold=k)
    ade=mean(prefix+'ade');motion=mean(prefix+'motion');f=mean('locked_fde')
    for j,m in enumerate(models):scores.append(dict(**meta,seed='pooled',model=m,nval=len(val),ntest=len(test),ade=ade[j],motion=motion[j],locked_fde=f,ratio=1,eligible=True))
    a,b=ade.argmin(),motion.argmin()
    decisions.append(dict(**meta,seed='pooled',eligible=18,baseline=models[a],winner=models[b],unconstrained=models[b],f_reference=f,f_selected=f,val_gap_pct=0,val_ade_a=ade[a],val_ade_b=ade[b],val_D_a=motion[a],val_D_b=motion[b]))
    for s,t in zip(SEEDS,tests):
     groups+=group(dict(**meta,seed=s),bl,cam,predictions(t,test,cam,a),predictions(t,test,cam,b),shared=True)
 return pd.DataFrame(decisions),pd.concat(groups),pd.DataFrame(scores)
def summarize(d,g,folder):
 d=d.copy();d['changed']=d.baseline!=d.winner
 r=d.groupby(['menu','domain']).agg(decisions=('winner','size'),eligible_mean=('eligible','mean'),opportunity=('eligible',lambda q:(q>1).sum()),changed=('changed','sum'),max_abs_gap=('val_gap_pct',lambda z:z.abs().max()))
 r.to_csv(folder/'coverage.csv')
 dd=g.drop(columns=['fold','seed']).groupby(['menu','domain','view','group'],as_index=False).mean(numeric_only=True)
 rows=[];seed=[]
 for (tag,n,j,s),a in g.groupby(['menu','domain','view','seed']):
  record=dict(menu=tag,domain=n,view=j,seed=s)
  for q in MET:
   record[q]=(a['a_'+q]-a['b_'+q]).sum()/a['cnt'if q=='turn' else'N'].sum()
  seed.append(record)
 pd.DataFrame(seed).to_csv(folder/'seeds.csv',index=False)
 for tag,x in dd.groupby('menu'):
  samples=[];sub=[]
  for ii,n in enumerate(DOM):
   for j in range(4):
    a=x[(x.domain==n)&(x.view==j)].sort_values('group')
    if j:assert np.array_equal(a.group,np.unique(ep['pid']))
    count=len(a);den=np.stack([a['cnt'if q=='turn'else'N'].values for q in MET],1)
    aa=a[['a_'+q for q in MET]].to_numpy();bb=a[['b_'+q for q in MET]].to_numpy()
    ref0=aa.sum(0)/den.sum(0);other=bb.sum(0)/den.sum(0);gain=ref0-other
    if j in [0,1]:
     W=np.random.default_rng(41291+(ii if j==0 else 808)).multinomial(count,[1/count]*count,size=20000)
     reps=W@(aa-bb)/(W@den);se=reps.std(0,ddof=1)
     standard=np.abs(reps[:,:3]-gain[:3])/np.maximum(se[:3],1e-12)
     samples.append(standard.max(1))
    for l,q in enumerate(MET):
     z=dict(menu=tag,domain=n,view=j,metric=q,n=den[:,l].sum(),groups=count,base=ref0[l],selected=other[l],gain=gain[l],relative_change_pct=100*(other[l]/ref0[l]-1))
     if j<=1:
      z.update(lo=np.quantile(reps[:,l],.025),hi=np.quantile(reps[:,l],.975))
      if l<3:z.update(se=se[l])
     sub.append(z)
  crit=np.quantile(np.max(samples,axis=0),.95)
  for z in sub:
   if 'se'in z:z.update(critical=crit,simlo=z['gain']-crit*z['se'],simhi=z['gain']+crit*z['se'])
   rows.append(z)
 u=pd.DataFrame(rows)
 u.to_csv(folder/'results.csv',index=False)
 brief=u.pivot(index=['menu','domain','view'],columns='metric',values='gain').reset_index()
 brief.to_csv(folder/'gains.csv',index=False)
 print(r.to_string());print(brief[brief.view.isin([0,1])].round(4).to_string(index=False))
if __name__=='__main__':
 d,g,v=exact()
 for m,x in zip(['decisions','groups','validation'],[d,g,v]):x.to_csv(OUT/(m+'.csv'),index=False)
 summarize(d,g,OUT)
