"""Compute per-window scores for the R18 completers at the original shared endpoints. No fitting."""
from pathlib import Path
import os,sys,argparse,itertools,csv
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'r18/scripts'))
import score as r
from fit import inp,split,mlp,predict,make,key,tasks,np,torch,get_context
import r19metric
OUTPUT=HERE/'scores'
FOLDS=('station','solo','spain','japan')
def load(t):
 seed=t[-1]
 weights=torch.load(key(*t).with_suffix('.pt'),weights_only=True,map_location='cpu')
 models={'E':mlp(seed,40),'C':mlp(seed+300,20),**{m:make(int(m[1:]),seed) for m in ['D24','D6','J24','J6']}}
 for m,model in models.items():model.load_state_dict(weights[m]);model.eval()
 return models.pop('E'),models.pop('C'),models
def physical(x,p,v,A):
 q=r.probe(x,p,v,A)
 return dict(speed=q['speed'],vector=q['velocity'],turn=q['turn'],cnt=q['cnt'])
def differences(p,y):
 # Equivalent to r19metric.losses(...)[motion] with explicit Euclidean norm.
 a=p-y[:,None]
 w=np.arange(1,13)[:,None]/12.
 c=np.zeros(a.shape[:-2]+(13,2))
 c[:,:,1:]=a-w*a[:,:,[-1]]
 def rate(h):
  z=c[:,:,h:]-c[:,:,:-h]
  return np.sqrt(z[...,0]**2+z[...,1]**2).mean(2)/(.4*h)
 return (rate(1)+rate(3))*.5
def score(arg):
 t,archive=arg
 n,k,i,s=t;tag=key(*t).name
 e,c,dec=load(t)
 tr,idx=split(n,k,i)
 x,y,_,b=[z[idx] for z in inp(n)]
 g,pr=predict(x,e,c)
 j=np.arange(len(x));id0=pr.argmax(1);goal=g[j,id0]
 errors={'bank':tag,'N':len(j),'r19_dime_max':0.}
 if archive:
  with np.load(archive/'frozen'/(tag+'.npz'))as q:
   for f,v in [('ev',idx),('tr',tr),('p',pr),('g',g)]:np.testing.assert_array_equal(q[f],v)
 a=[];d=[];endpoint=0.
 for start in range(0,len(x),96):
  sl=slice(start,start+96);N=len(x[sl])
  goals=g[sl].reshape(-1,2);ref=np.repeat(y[sl],20,0)
  p=r.complete(np.repeat(x[sl],20,0),goals,dec)
  endpoint=max(endpoint,np.max(np.abs(p[:,:,-1]-goals[:,None])))
  a.append(r.posloss(p,ref).reshape(N,20,-1))
  ds=differences(p,ref)
  delta=np.abs(r19metric.losses(p[:20],ref[:20])['motion']-ds[:20]).max()
  errors['r19_dime_max']=max(errors['r19_dime_max'],delta)
  d.append(ds.reshape(N,20,-1))
 a=np.concatenate(a);d=np.concatenate(d)
 assert endpoint==0 and errors['r19_dime_max']<1.e-10
 errors['max_endpoint_error']=endpoint
 out=dict(idx=idx,block=b,methods=np.array(r.METHODS),ade=a.min(1)/100.,motion=d.min(1),locked_ade=a[j,id0]/100.,locked_motion=d[j,id0],locked_fde=r.length(goal-y[:,-1]),action=id0)
 if i==-1:
  with np.load(r.ROOT/'data/probe'/(n+'.npz')) as probe:
   p=r.complete(x,goal,dec)
   out.update(physical(x,p,probe['v'][idx],probe['A']))
   errors['locked_ade_replay_m']=np.abs(r.posloss(p,y)*.01-out['locked_ade']).max()
   errors['locked_dime_replay_mps']=np.abs(differences(p,y)-out['locked_motion']).max()
   assert errors['locked_ade_replay_m']<5.e-6
  with np.load(r.ROOT/'data/NC14/data/terrace1_main_std.npz')as q:v=q['v']
  A=np.diff(np.eye(13)[::3],axis=0)/1.2
  for view in (0,1):
   xx=v[:,view,:8];yy=v[:,1-view,8:]
   gg,pp=predict(xx,e,c)
   action=pp.argmax(1);dest=gg[np.arange(len(v)),action]
   cp=r.complete(xx,dest,dec)
   assert np.max(np.abs(cp[:,:,-1]-dest[:,None]))==0.
   z=physical(xx,cp,A@v[:,1-view,7:],A)
   z.update(locked_fde=r.length(dest-yy[:,-1]),locked_ade=r.posloss(cp,yy)/100.,action=action)
   out.update({f'c{view}_'+k:v for k,v in z.items()})
 if archive:
  with np.load(archive/'eval'/(tag+'.npz'))as q:
   np.testing.assert_array_equal(q['idx'],idx);np.testing.assert_array_equal(q['block'],b)
   np.testing.assert_array_equal(q['ids'][:,0],id0)
   pairs=[('minADE','ade',100),('action','locked_ade',100),('primaryFDE','locked_fde',100)]
   if i==-1:pairs+=[('score_'+a,b,1)for a,b in [('turn','turn'),('speed','speed'),('velocity','vector'),('cnt','cnt')]]
   for source,dest,scale in pairs:
    errors['r18_'+source+'_max']=np.max(abs(q[source]-out[dest]*scale))
    np.testing.assert_allclose(q[source],out[dest]*scale,rtol=0,atol=1.e-9)
 for m,w in out.items():
  if m!='methods':assert np.isfinite(w).all()
 temp=OUTPUT/(tag+'.tmp')
 with temp.open('wb')as f:np.savez_compressed(f,**out)
 temp.replace(OUTPUT/(tag+'.npz'))
 print(tag,len(idx),flush=True)
 return errors
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--archive',type=Path,help='Optional path to extracted R18 containing frozen/ and eval/, for comparison.')
 p.add_argument('--jobs',type=int,default=3)
 args=p.parse_args()
 OUTPUT.mkdir(exist_ok=True)
 jobs=[(t,args.archive)for t in tasks()]
 with get_context('fork').Pool(args.jobs)as pool:
  rows=list(pool.imap_unordered(score,jobs))
 with open(HERE/('audit.csv' if args.archive else 'replay.csv'),'w')as handle:
  writer=csv.DictWriter(handle,fieldnames=list(dict.fromkeys(k for row in sorted(rows,key=lambda q:-len(q)) for k in row)))
  writer.writeheader();writer.writerows(sorted(rows,key=lambda q:q['bank']))
