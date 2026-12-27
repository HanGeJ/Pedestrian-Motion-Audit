"""Score inner and outer fits. The action argmax uses no test outcomes."""
from fit import *
from expanded import NAMES,paths,hull_distance
OUT=ROOT/'eval'
METHODS=list(NAMES)+['D24','D6','P6','J24','J6']
POL=['score','medoid','cv','nearest','exact']
def length(z):return np.linalg.norm(z,axis=-1)
@torch.inference_mode()
def complete(x,g,nets):
 pred=paths(x,g)
 R,F,h=xy(x);g0=((g-x[:,-1])[:,None]@R)[:,0]
 X=raw(F,h,T(g0));q=nets['D24'].Q[:,:2].numpy().astype(float)
 l=pred[:,0]
 others=[]
 for key in METHODS[13:]:
  if key=='P6':r=q@(q.T@res)
  else:
   r=nets[key](X).numpy()@R.transpose(0,2,1)
   if key=='D24':res=r
  y=l.copy();y[:,:11]+=r;others.append(y)
 p=np.concatenate((pred,np.stack(others,1)),1)
 assert np.isfinite(p).all()and np.max(abs(p[:,:,-1]-g[:,None]))==0
 return p
def probe(x,p,v,A):
 full=np.concatenate([np.broadcast_to(x[:,None,-1:, :],(len(x),len(METHODS),1,2)), p],axis=2)
 w=A@full
 speed=length(v);ps=length(w)
 def angle_change(t):return np.diff(np.arctan2(t[...,1],t[...,0]),axis=-1)
 diff=angle_change(w)-angle_change(v)[:,None]
 err=np.abs((diff+np.pi)%(2*np.pi)-np.pi)*180/np.pi
 err[np.minimum(ps[:,:,1:],ps[:,:,:-1])<1e-8]=180.
 keep=(np.minimum(speed[:,1:],speed[:,:-1])>=.30)
 return dict(turn=(err*keep[:,None]).sum(2),cnt=keep.sum(1),speed=np.abs(ps-speed[:,None]).mean(2)*100,velocity=length(w-v[:,None]).mean(2)*100)
def posloss(p,y):return 100*length(p-y[:,None]).mean(-1)
def allade(x,y,g,nets):
 # 20 candidates per model. Independent minADE may pick different endpoints.
 a=[]
 for b in range(0,len(x),96):
  sl=slice(b,b+96);N=len(x[sl])
  p=complete(np.repeat(x[sl],20,0),g[sl].reshape(-1,2),nets)
  a.append(posloss(p,np.repeat(y[sl],20,0)).reshape(N,20,-1))
 return np.concatenate(a)
def policy(x,g,p):
 # purely observable inputs
 i=p.argmax(1)
 medoid=(length(g[:,:,None]-g[:,None,:])*p[:,None,:]).sum(-1).argmin(1)
 cv=x[:,-1]+4*(x[:,-1]-x[:,-4])
 return [i,medoid,length(g-cv[:,None]).argmin(1)]
def select(n,k,i,s):
 a=np.load(key(n,k,i,s).with_suffix('.npz'))
 idx=a['ev'];g=a['g'];p=a['p']
 assert np.array_equal(split(n,k,i)[1],idx)
 x,y,f,b=[z[idx] for z in inp(n)]
 pars=torch.load(key(n,k,i,s).with_suffix('.pt'),weights_only=True,map_location='cpu')
 nets={m:make(int(m[1:]),s)for m in ['D24','D6','J24','J6']}
 for m,z in nets.items():z.load_state_dict(pars[m]);z.eval()
 j=np.arange(len(x));ids=policy(x,g,p)
 dist=length(g-y[:,None,-1]);ids.append(dist.argmin(1))
 ade=allade(x,y,g,nets);m=ade.argmin(1)
 metrics=dict(idx=idx,block=b,ids=np.stack(ids,1),minADE=ade.min(1),minFDE=dist.min(1)*100,
  fde_at_min=dist[j[:,None],m]*100,ade_at_nearest=ade[j,ids[3]],
  d24lock=ade[j,m[:,13]],reverse=ade[j[:,None],m,13],choice=m,
  action=ade[j,ids[0]],switch=(m!=m[:,[13]]).astype(float),primaryFDE=dist[j,ids[0]]*100)
 if i>=0:
  # No off-grid measurements used during model selection.
  return metrics
 q=np.load(ROOT/'data'/'probe'/(n+'.npz'))
 for l,tag in enumerate(POL):
  goal=g[j,ids[l]] if tag!='exact' else y[:,-1]
  P=complete(x,goal,nets)
  score=posloss(P,y)
  if tag!='exact':np.testing.assert_allclose(score,ade[j,ids[l]],atol=.0005)
  metrics[tag]=score;metrics[tag+'_fde']=100*length(goal-y[:,-1])
  if tag in ('score','exact'):
   for k2,h in [(7,'7'),(13,'13')]:
    metrics[tag+'_O'+h]=score[:,:k2].min(1)
    metrics[tag+'_H'+h]=100*hull_distance(P[:,:k2],y)
    assert np.max(metrics[tag+'_H'+h]-metrics[tag+'_O'+h])<1e-6
   for k2,r in probe(x,P,q['v'][idx],q['A']).items():metrics[tag+'_'+k2]=r
 return metrics
def job(args):
 n,k,i,s=args;fn=OUT/(key(*args).stem+'.npz')
 if fn.exists():return
 t=select(*args)
 temp=fn.with_suffix('.tmp')
 with temp.open('wb') as w:np.savez_compressed(w,**t)
 temp.replace(fn);print(fn.stem,flush=True)
if __name__=='__main__':
 OUT.mkdir(exist_ok=True)
 with get_context('fork').Pool(int(os.getenv('NJ','4')))as pool:
  list(pool.imap_unordered(job,tasks()))
 print('Scored all 72 banks',flush=True)
