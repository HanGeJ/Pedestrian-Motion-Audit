"""Exploratory nested controls. Objective is acceleration-independent squared velocity error after removal of time mean."""
from report import *
def nets(t):
 n,k,i,s=t
 pars=torch.load(key(*t).with_suffix('.pt'),weights_only=True,map_location='cpu')
 dec={m:make(int(m[1:]),s) for m in ['D24','D6','J24','J6']}
 for m,z in dec.items():z.load_state_dict(pars[m]);z.eval()
 e=mlp(s,40);c=mlp(s+300,20)
 e.load_state_dict(pars['E']);c.load_state_dict(pars['C'])
 return e.eval(),c.eval(),dec
def vmse(x,p,y):
 r=p-y[:,None]
 d=np.diff(r,axis=2,prepend=np.zeros_like(r[:,:,:1]))/.4
 cost=np.sum((d-d.mean(2,keepdims=True))**2,3).mean(2)
 check=(d**2).sum(3).mean(2)-(r[:,:,-1]**2).sum(2)/(4.8**2)
 assert np.max(abs(cost-check))<1e-8
 return cost
def inner(t):
 n,k,i,s=t
 v=np.load(key(*t).with_suffix('.npz'));ev=v['ev'];x,y=[a[ev]for a in inp(n)[:2]]
 g=v['g'];pr=v['p'];ids=policy(x,g,pr)+[length(g-y[:,None,-1]).argmin(1)]
 _,_,dec=nets(t)
 out={}
 for a,tag in enumerate(POL):
  goal=g[np.arange(len(x)),ids[a]] if a!=4 else y[:,-1]
  if a==0:
   p=complete(x,goal,dec)
   out['vmse']=vmse(x,p,y)
   out[tag]=posloss(p[:,:13],y)
  else:out[tag]=posloss(paths(x,goal),y)
 return out
def held(t):
 n,k,i,s=t
 v=np.load(key(*t).with_suffix('.npz'));ev=v['ev'];x,y=[a[ev]for a in inp(n)[:2]]
 _,_,dec=nets(t)
 goal=v['g'][np.arange(len(x)),v['p'].argmax(1)]
 return vmse(x,complete(x,goal,dec),y)
def cmpviews(t,sel):
 # Source history and one forecast per available ordered pair, reference may change.
 a=np.load(ROOT/'data/NC14/data/terrace1_main_std.npz');v=a['v'];win=a['window']
 E,C,dec=nets(t)
 per=[]
 A=np.diff(np.eye(13)[::3],axis=0)/1.2
 for c in (0,1):
  x=v[:,c,:8];G,pr=predict(x,E,C);goal=G[np.arange(len(x)),pr.argmax(1)]
  p=complete(x,goal,dec)
  for kind,cam in [('same',c),('opposite',1-c)]:
   y=v[:,cam,8:]
   observed=A@v[:,cam,7:]
   q=probe(x,p,observed,A);q['ADE']=posloss(p,y);q['FDE']=100*length(goal-y[:,-1])
   d={'cnt':q['cnt'],'FDE':q['FDE']}
   for label,ix in sel.items():
    for metric in ['turn','speed','velocity','ADE']:d[label+'_'+metric]=q[metric][:,ix]
   df=pd.DataFrame(dict(view=kind,window=win,pid=a['key'][:,1],**d))
   per.append(df)
 return pd.concat(per).groupby(['view','window','pid'],as_index=False).mean(numeric_only=True)
def go(t):
 n,k=t
 L=[inner((n,k,i,s))for i in (0,1)for s in seeds]
 iv={tag:np.concatenate([r[tag]for r in L]).mean(0) for tag in L[0]}
 q,old=pick(n,k);j=iv['vmse'].argmin()
 assert np.allclose(iv['score'],old['action'][:13])
 q['motion']=j;sel={m:q[m]for m in ['lock','best','motion']}
 te=[load(n,k,-1,s)for s in seeds];idx=te[0]['idx'];block=te[0]['block']
 mean=lambda m:np.mean([a[m]for a in te],axis=0)
 data=dict(n=np.ones(len(idx)),numturn=mean('score_cnt'))
 testcost=np.mean([held((n,k,-1,s))for s in seeds],axis=0)
 chosen=dict(domain=n,fold=k,**{m:METHODS[ii]for m,ii in sel.items()})
 for pol in POL:
  r=iv[pol].argmin();chosen['R_'+pol]=METHODS[r]
  data['R_'+pol]=mean(pol)[:,r];data['D_'+pol]=mean(pol)[:,13];data['F_'+pol]=mean(pol+'_fde')
  data['J_'+pol]=mean(pol)[:,16]
 for m,ix in sel.items():
  for met in ['score','score_turn','score_speed','score_velocity','minADE']:
   data[m+'_'+met]=mean(met)[:,ix]
  data[m+'_vmse']=testcost[:,ix]
 results=pd.DataFrame(dict(domain=n,fold=k,block=block,**data)).groupby(['domain','fold','block'],as_index=False).sum(numeric_only=True)
 camera=pd.concat([cmpviews((n,k,-1,s),sel)for s in seeds]).groupby(['view','window','pid'],as_index=False).mean(numeric_only=True)
 camera['n']=1;camera['domain']=n;camera['fold']=k
 assert len(camera)==1056 and camera.pid.nunique()==9
 return chosen,results,camera.groupby(['domain','fold','view','pid'],as_index=False).sum(numeric_only=True).drop(columns=['window'])
def compute(G,V):
 fams= {'policy':[], 'velocity':[]}
 summary=[]
 for pol in POL:
  field='gain_'+pol;G[field]=G['R_'+pol]-G['D_'+pol];fams['policy'].append((field,field,'n'))
  for name,a in G.groupby('domain'):
   summary.append(dict(domain=name,policy=pol,**{key:a[key+'_'+pol].sum()/a.n.sum()for key in ['F','R','D','J']}))
 tab(pd.DataFrame(summary),'adaptive_rules')
 def compare(df,methods,den,fs):
  z=[]
  for metric in methods:
   N=den if metric.endswith('turn')else'n'
   for m in ('best','lock'):
    field=m+'_minus_motion_'+metric;df[field]=df[m+'_'+metric]-df['motion_'+metric]
    fs.append((field,field,N))
   for name,u in df.groupby('domain'):
    z.append(dict(domain=name,metric=metric,**{key:u[key+'_'+metric].sum()/u[N].sum()for key in ['best','lock','motion']}))
  return pd.DataFrame(z)
 tab(compare(G,['score','score_turn','score_speed','score_velocity','minADE','vmse'],'numturn',fams['velocity']),'motion_test')
 tab(ci_table(G,fams),'extra_intervals')
 allV=[];allz=[]
 for v,h in V.groupby('view'):
  df=h.groupby(['domain','pid'],as_index=False).mean(numeric_only=True).rename(columns={'pid':'block'})
  # Treat entire identities as resampling groups; same draw for all pipelines.
  metrics=['turn','velocity','speed','ADE']
  M=[];r=compare(df,metrics,'cnt',M)
  r['view']=v;allV.append(r)
  for metric in metrics:
   field='best_minus_lock_'+metric;df[field]=df['best_'+metric]-df['lock_'+metric]
   M.append((field,field,'cnt'if metric=='turn'else'n'))
  W=np.random.default_rng(11838).multinomial(9,[1/9]*9,size=20000)
  for name,u in df.groupby('domain'):
   assert u.n.sum()==528 and np.array_equal(u.block.unique(),np.sort(df.block.unique()))
   for label,key0,den in M:
    a=u[key0].to_numpy();b=u[den].to_numpy();est=a.sum()/b.sum()
    d=W@a/(W@b);sd=d.std(ddof=1)
    allz.append((dict(domain=name,view=v,contrast=label,estimate=est,se=sd,positive_IDs=int(sum(a>0))),abs(d-est)/max(sd,1.e-13)))
 crit=np.quantile(np.stack([d for _,d in allz]).max(0),.95)
 tab(pd.DataFrame([dict(**r,critical=crit,simlo=r['estimate']-crit*r['se'],simhi=r['estimate']+crit*r['se'])for r,_ in allz]),'terrace_intervals')
 tab(pd.concat(allV),'terrace')
if __name__=='__main__':
 if '--groups'not in sys.argv:
  with get_context('fork').Pool(int(os.getenv('NJ','4'))) as pool:out=pool.map(go,list(itertools.product(names,(0,1))))
  c,g,v=zip(*out);tab(pd.DataFrame(c),'extra_choices');tab(pd.concat(g),'extra_groups');tab(pd.concat(v),'terrace_ID')
 compute(pd.read_csv(RES/'extra_groups.csv'),pd.read_csv(RES/'terrace_ID.csv'))
