"""Fixed-output arithmetic identity for the shared goal. No endpoint intervention in the net."""
from extra import *
def components(p,y,j,k):
 a,b=p[:,j]-y,p[:,k]-y
 assert np.max(abs(a[:,-1]-b[:,-1]))==0
 c=a[:,[-1]]*np.arange(1,13)[None,:,None]/12
 u,v=a-c,b-c
 den=length(a)+length(b)
 def ratio(z):return np.divide(z,den,out=np.zeros_like(z),where=den>0)
 rad=ratio(((u-v)*(u+v)).sum(2));cross=ratio(2*(c*(u-v)).sum(2))
 delta=length(a)-length(b)
 np.testing.assert_allclose(delta,rad+cross,atol=2.e-9)
 return {key:100*value.mean(1)for key,value in dict(raw=delta,rad=rad,cross=cross,center=length(u)-length(v),reflect=length(u-c)-length(v-c)).items()}
def sub(t):
 n,k=t;sel,_=pick(n,k);x,y,_,block=inp(n)
 summaries=[]
 for s in seeds:
  tup=n,k,-1,s
  q=np.load(key(*tup).with_suffix('.npz'));idx=q['ev']
  g=q['g'][np.arange(len(idx)),q['p'].argmax(1)]
  _,_,dec=nets(tup)
  p=complete(x[idx],g,dec)
  for label,w,r in [('decision',sel['best'],sel['lock']),('rule',sel['R13'],13)]:
   summaries.append(pd.DataFrame(dict(domain=n,fold=k,block=block[idx],pair=label,n=1,**components(p,y[idx],w,r))))
 return pd.concat(summaries).groupby(['domain','fold','block','pair'],as_index=False).sum(numeric_only=True)
def compute():
 u=pd.read_csv(RES/'interaction_groups.csv')
 a=u[u.pair=='decision'].copy()
 for pair in ['decision','rule']:
  v=u[u.pair==pair];assert np.array_equal(v.block,a.block)and np.array_equal(v.n,a.n)
  for f in ['raw','center','rad','cross','reflect']:a[pair+'_'+f]=v[f].to_numpy()
 for c in list(a.columns):
  if c=='n' or c.startswith('decision_') or c.startswith('rule_'):a[c]=a[c]/3
 f=[(c,c,'n')for c in a.columns if c.startswith('decision_') or c.startswith('rule_')]
 D=ci_table(a,{'interaction':f});tab(D,'interaction')
 print(D.pivot(index='domain',columns='contrast',values='estimate').round(3).to_string())
 z=pd.read_csv(RES/'intervals.csv')
 for name in names:
  for variable,ref in [('decision_raw','dADE'),('rule_raw','Gain')]:
   assert abs(D.query("domain==@name and contrast==@variable").estimate.item()-z.query("domain==@name and contrast==@ref").estimate.item())<1e-5
if __name__=='__main__':
 if '--groups' not in sys.argv:
  with get_context('fork').Pool(4)as pool:tab(pd.concat(pool.map(sub,list(itertools.product(names,[0,1])))),'interaction_groups')
 compute()
