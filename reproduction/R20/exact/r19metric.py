"""Endpoint-drift invariant velocity discrepancy; SI units with coordinates in metres."""
import numpy as np
def norm(x):
 return np.hypot(x[...,0],x[...,1])
def losses(pred,y,dt=.4,spans=(1,3)):
 """pred [B,K,T,2], y [B,T,2]. Common observed start; no ground-truth selection here."""
 err=np.asarray(pred,dtype=np.float64)-np.asarray(y,dtype=np.float64)[:,None]
 T=err.shape[-2]
 if dt<=0 or any(h>T or h<1 for h in spans): raise ValueError('bad step or span')
 e=np.pad(err,((0,0),(0,0),(1,0),(0,0)));d=e[:,:,[-1]]
 c=e-(np.arange(T+1)[:,None]/T)*d
 def rates(a,h):return norm(a[:,:,h:]-a[:,:,:-h]).mean(2)/(dt*h)
 velocities=[rates(c,h)for h in spans]
 return dict(ade=norm(err).mean(2),fde=norm(err[:,:,-1]),center=norm(c[:,:,1:]).mean(2),
             speed_raw=np.mean([rates(e,h)for h in spans],axis=0),
             motion=np.mean(velocities,axis=0),short=velocities[0],long=velocities[-1])
