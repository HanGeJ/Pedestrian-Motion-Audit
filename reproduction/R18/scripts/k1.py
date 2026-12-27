"""Post-hoc robustness of fixed-goal comparisons to an independently trained K=1 forecaster."""
from extra import *
def single(t):
 n,k,i,s=t
 x,y=inp(n)[:2];train,ev=split(n,k,i)
 f,h,z=xy(x[train],y[train]);f=f.clamp(-15,15)
 e=mlp(s,2);opt=torch.optim.AdamW(e.parameters(),lr=.003,weight_decay=.0003)
 sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,42,eta_min=.00008)
 gen=torch.Generator().manual_seed(s+803)
 for _ in range(42):
  for b in torch.randperm(len(f),generator=gen).split(128):
   opt.zero_grad(set_to_none=True)
   loss=norm(e(f[b])+h[b]*12-z[b,-1]).mean();loss.backward();torch.nn.utils.clip_grad_norm_(e.parameters(),10);opt.step()
  sch.step()
 with torch.no_grad():
  R,F,H=xy(x[ev]);val=e(F.clamp(-15,15))+H*12
  goal=x[ev,-1]+(val.numpy()[:,None]@R.transpose(0,2,1))[:,0]
 return goal
def run(t):
 n,k=t
 x,y,_,b=inp(n);sel,_=pick(n,k)
 rows=[];choice=[];preds={}
 for policy0 in ('k1','medoid'):
  vals=[];tests=[]
  for i in [0,1,-1]:
   for s in seeds:
    key0=(n,k,i,s);z=np.load(key(*key0).with_suffix('.npz'));j=z['ev']
    _,_,dec=nets(key0)
    if policy0=='k1':g=single(key0);preds[f'g{i}_{s}']=g
    else:g=z['g'][np.arange(len(j)),policy(x[j],z['g'],z['p'])[1]]
    P=complete(x[j],g,dec);ade=posloss(P,y[j])
    if i>=0:vals.append(ade);continue
    probes=np.load(ROOT/'data/probe'/(n+'.npz'))
    tests.append(dict(ade=ade,fde=100*length(y[j,-1]-g),**probe(x[j],P,probes['v'][j],probes['A'])))
  a=np.concatenate(vals).mean(0)
  r,l,m=a[:13].argmin(),a.argmin(),sel['best']
  choice.append(dict(domain=n,fold=k,policy=policy0,rule=METHODS[r],best=METHODS[m],lock=METHODS[l]))
  data={v:np.mean([q[v]for q in tests],axis=0)for v in tests[0]}
  store=dict(n=np.ones(len(j)),turnN=data['cnt'],fde=data['fde'])
  for v in ('ade','turn','velocity','speed'):
   for met,idx in [('R13',r),('D24',13),('J24',16),('best',m),('lock',l)]:
    store[v+'_'+met]=data[v][:,idx]
  d=pd.DataFrame(dict(domain=n,fold=k,block=b[j],policy=policy0,**store))
  rows.append(d.groupby(['domain','fold','block','policy'],as_index=False).sum(numeric_only=True))
 np.savez_compressed(SAVE/f'K1_{n}_{k}.npz',**preds)
 return pd.concat(rows),pd.DataFrame(choice)
def process():
 G=pd.read_csv(RES/'other_groups.csv')
 D=G[G.policy=='k1'].copy();options=[];rows=[]
 for pol in ['k1','medoid']:
  a=G[G.policy==pol]
  assert np.array_equal(a.block,D.block)
  for var in ['ade','turn','speed','velocity']:
   ref='turnN' if var=='turn' else 'n'
   for label,left,right in [('gain','R13','D24'),('decision','best','lock')]:
    tag='_'.join([pol,label,var]);D[tag]=(a[var+'_'+left]-a[var+'_'+right]).to_numpy()
    options.append((tag,tag,ref))
   for dom,u in a.groupby('domain'):
    rows.append(dict(domain=dom,policy=pol,metric=var,FDE=u.fde.sum()/u.n.sum(),**{m:u[var+'_'+m].sum()/u[ref].sum() for m in ['R13','D24','J24','best','lock']}))
 tab(pd.DataFrame(rows),'other');tab(ci_table(D,{'additional':options}),'other_intervals')
if __name__=='__main__':
 if '--groups'not in sys.argv:
  with get_context('fork').Pool(4)as pool:g,c=zip(*pool.map(run,list(itertools.product(names,[0,1]))))
  tab(pd.concat(g),'other_groups');tab(pd.concat(c),'other_choices')
 process()
