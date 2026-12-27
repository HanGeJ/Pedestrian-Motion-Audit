"""Nested decisions, out-of-fold metrics and grouped simultaneous contrasts."""
from score import *
import pandas as pd
RES=ROOT/'results'
def load(n,k,i,s):
 with np.load(OUT/(key(n,k,i,s).stem+'.npz'))as a:return dict(a)
def pick(n,k):
 val=[load(n,k,i,s) for i in [0,1]for s in seeds]
 for s in range(3):
  rows=np.concatenate([v['idx']for v in val[s::3]])
  assert np.array_equal(np.sort(rows),split(n,k,-1)[0])
 means={m:np.concatenate([v[m]for v in val]).mean(0) for m in ['action','minADE','ade_at_nearest']}
 j=np.argmin(means['action']);l=np.argmin(means['minADE'])
 p={'R7':np.argmin(means['action'][:7]),'R13':np.argmin(means['action'][:13]),'lock':j,'best':l,'fdelock':np.argmin(means['ade_at_nearest'])}
 return p,means
def ci_table(G,fams,domain_names=names,B=20000):
 # G columns carry sums over rows; n and numturn are denominators.
 rows=[]
 for fid,(family,items)in enumerate(fams.items()):
  draws=[];details=[]
  for idx,n in enumerate(domain_names):
   u=G[G.domain==n].sort_values('block')
   M=len(u)
   W=np.random.default_rng(18471+idx).multinomial(M,np.full(M,1/M),size=B)
   for label,field,den in items:
    x=u[field].to_numpy();cnt=u[den].to_numpy()
    est=x.sum()/cnt.sum();z=(W@x)/(W@cnt);sd=z.std(ddof=1)
    draws.append(np.abs(z-est)/max(1.e-13,sd))
    details.append(dict(domain=n,family=family,contrast=label,estimate=est,se=sd,
      lo=np.quantile(z,.025),hi=np.quantile(z,.975),groups=M,n=cnt.sum(),positive=int((x>0).sum())))
  cv=np.quantile(np.max(draws,0),.95)
  for u in details:
   h=cv*u['se'];rows.append(dict(**u,critical=cv,simlo=u['estimate']-h,simhi=u['estimate']+h))
 return pd.DataFrame(rows)
def tab(df,tag):df.to_csv(RES/(tag+'.csv'),index=False)
def go():
 rows=[];choice=[];validation=[];inter=[];perseed=[];sums=[];bands=[]
 for n in names:
  full=[];idxs=[]
  x,y,f,block=inp(n)
  for k in (0,1):
   sel,vals=pick(n,k)
   for j,m in enumerate(METHODS):
    validation.append(dict(domain=n,fold=k,method=m,**{q:v[j]for q,v in vals.items()}))
   te=[load(n,k,-1,s)for s in seeds]
   idx=te[0]['idx'];idxs.append(idx)
   assert all((q['idx']==idx).all()for q in te)
   # Average scores over fitted seeds, without averaging trajectories.
   met={key:np.mean([q[key]for q in te],axis=0) for key in te[0] if key not in ['idx','ids','block','choice']}
   for pol in ('score','medoid','nearest','cv','exact'):
    for j in [*METHODS,*list(sel)]:
     w=sel[j] if j in sel else METHODS.index(j)
     a=met[pol][:,w]
     sub=dict(domain=n,fold=k,policy=pol,method=j,actual=METHODS[w],n=len(idx),FDE=met[pol+'_fde'].mean(),ADE=a.mean())
     if pol in ('score','exact'):
      sub.update(turn=met[pol+'_turn'][:,w].sum()/met[pol+'_cnt'].sum(),velocity=met[pol+'_velocity'][:,w].mean(),speed=met[pol+'_speed'][:,w].mean(),turnN=met[pol+'_cnt'].sum())
     rows.append(sub)
   q={m:j for j,m in enumerate(METHODS)};q.update(sel)
   a0=sel['lock'];a1=sel['best']
   choice.append(dict(domain=n,fold=k,n=len(idx),**{u:METHODS[j]for u,j in sel.items()},
    inner_lock_adv=vals['action'][a1]-vals['action'][a0],inner_min_cost=vals['minADE'][a0]-vals['minADE'][a1],
    test_lock_adv=(met['action'][:,a1]-met['action'][:,a0]).mean(),test_turn_adv=(met['score_turn'][:,a1]-met['score_turn'][:,a0]).sum()/met['score_cnt'].sum()))
   for key0,im in q.items():
    z=dict(domain=n,fold=k,method=key0,actual=METHODS[im],n=len(idx))
    for a in ('minADE','fde_at_min','d24lock','reverse','switch','action','ade_at_nearest'):
     z[a]=met[a][:,im].mean()
    z.update(minFDE=met['minFDE'].mean(),scoreFDE=met['score_fde'].mean(),gain_locked=z['d24lock']-met['minADE'][:,13].mean(),
        gain_best=z['minADE']-met['minADE'][:,13].mean(),gain_reverse=z['minADE']-z['reverse'])
    inter.append(z)
   for s,z in zip(seeds,te):
    for pol in ['score','exact','nearest','medoid','cv']:
     perseed.append(dict(domain=n,fold=k,seed=s,policy=pol,n=len(idx),FDE=z[pol+'_fde'].mean(),**{m:z[pol][:,j].mean()for m,j in q.items()}))
   A=met['score'];D=A[:,13]
   c=dict(n=np.ones(len(idx)),numturn=met['score_cnt'],
     Gain=A[:,sel['R13']]-D,R7=A[:,sel['R7']]-D,H13=met['score_H13']-D,H7=met['score_H7']-D,O13=met['score_O13']-D,
     P6=A[:,15]-D,D6=A[:,14]-D,J24=A[:,16]-D,J6=A[:,17]-D,
     dADE=A[:,a1]-A[:,a0],dTurn=met['score_turn'][:,a1]-met['score_turn'][:,a0],
     dSpeed=met['score_speed'][:,a1]-met['score_speed'][:,a0],dVel=met['score_velocity'][:,a1]-met['score_velocity'][:,a0],
     dMin=met['minADE'][:,a1]-met['minADE'][:,a0],dRuleTurn=met['score_turn'][:,sel['R13']]-met['score_turn'][:,13],
     dFDELock=A[:,sel['fdelock']]-A[:,a0],dMinTurn=met['score_turn'][:,sel['fdelock']]-met['score_turn'][:,a0],
     dRuleSpeed=met['score_speed'][:,sel['R13']]-met['score_speed'][:,13],dRuleVel=met['score_velocity'][:,sel['R13']]-met['score_velocity'][:,13])
   for pol in ['medoid','cv','nearest','exact']:
    c[pol]=met[pol][:,sel['R13']]-met[pol][:,13]
   for tag in ['score','exact']:
    for probe1 in ['H7','H13','O7','O13']:
     c[tag+'_'+probe1]=met[tag+'_'+probe1]
   for m,w in q.items():
    for tag in ['action','minADE','score_speed','score_turn','score_velocity','exact']:
     c[tag+'_'+m]=met[tag][:,w]
   full.append(pd.DataFrame(dict(domain=n,block=block[idx],fold=k,**c)))
   # Primary FDE bins; windows can move between bins across seeds.
   for se,z in zip(seeds,te):
    for binidx,(lo,hi)in enumerate(zip([0,50,100,200,400],[50,100,200,400,np.inf])):
     mask=(z['primaryFDE']>=lo)&(z['primaryFDE']<hi)
     p=z['action'][mask]
     bands.append(dict(domain=n,fold=k,seed=se,band=binidx,lo=lo,hi=hi,N=mask.sum(),gain=(p[:,sel['R13']]-p[:,13]).sum(),turn=(z['score_turn'][mask,sel['R13']]-z['score_turn'][mask,13]).sum(),turnN=z['score_cnt'][mask].sum()))
  assert np.array_equal(np.sort(np.concatenate(idxs)),np.arange(len(x)))
  _d=pd.concat(full)
  agg=_d.groupby(['domain','block','fold'],as_index=False).sum(numeric_only=True)
  sums.append(agg)
 G=pd.concat(sums,ignore_index=True)
 tab(G,'groups')
 tab(pd.DataFrame(validation),'inner');tab(pd.DataFrame(choice),'choices');tab(pd.DataFrame(inter),'reselection_byfold')
 tab(pd.DataFrame(perseed),'seed_metrics');tab(pd.DataFrame(rows),'metrics_byfold')
 B=pd.DataFrame(bands).groupby(['domain','band','lo','hi'],as_index=False).sum(numeric_only=True)
 B['turn_gain']=B.turn/B.turnN;B['ADE_gain']=B.gain/B.N
 tab(B.drop(columns=['fold','seed','turn']),'error_bins')
 aggregate(pd.DataFrame(rows),pd.DataFrame(inter),G)
def aggregate(F,I,G):
 def merge(a,keys,metrics):
  result=[]
  for k,b in a.groupby(keys,sort=False):
   r=dict(zip(keys,k));r['n']=b.n.sum()
   for m in metrics:
    if np.isfinite(b[m]).all():r[m]=np.average(b[m],weights=b.n if m!='turn'else b.turnN)
   result.append(r)
  return pd.DataFrame(result)
 M=merge(F,['domain','policy','method'],['FDE','ADE','turn','speed','velocity'])
 tab(M,'metrics')
 tab(merge(I,['domain','method'],[c for c in I.columns if c not in ('fold','actual','domain','method','n')]),'reselection')
 den=lambda k:'numturn' if k in ('dTurn','dRuleTurn','dMinTurn')else'n'
 fams={t:[(k,k,den(k))for k in labels.split()]for t,labels in [
 ('primary','Gain dADE dTurn'),('other_motion','dSpeed dVel dMin dRuleTurn dRuleSpeed dRuleVel dFDELock dMinTurn'),
 ('decoder','R7 H13 H7 O13 P6 D6 J24 J6'),('policy','medoid cv nearest exact')]}
 U=ci_table(G,fams)
 tab(U,'intervals')
 print(M[(M.policy=='score') & (M.method.isin(['D24','R13','P6','D6','lock','best']))].round(3).to_string(index=False))
 print(U[U.family=='primary'][['domain','contrast','estimate','simlo','simhi']].round(3).to_string(index=False))
if __name__=='__main__':
 if '--groups'in sys.argv:aggregate(*[pd.read_csv(RES/(s+'.csv'))for s in ('metrics_byfold','reselection_byfold','groups')])
 else:go()
