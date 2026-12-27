"""Generate withheld-frames motion probes from the NC13 archive and verify NC15 alignment.
Usage: python scripts/native.py /path/to/NC13_Repro.zip
"""
import numpy as np
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import sys
root=Path(__file__).resolve().parents[1]
def probe(y,hz):
 h=round(.4*hz);j=np.arange(1,12*h+1)
 # LS fit per segment excluding every grid knot. No shared time point with the targets.
 L=np.zeros((4,len(j)))
 for m in range(4):
  ids=(j>3*m*h)&(j<3*(m+1)*h)&(j%h!=0)
  u=j[ids]/hz;u-=u.mean();L[m,ids]=u/(u@u)
 B=np.maximum(1-np.abs(j[:,None]/h-np.arange(13)[None,:]),0)
 assert np.max(abs(B.sum(1)-1))<1e-10 and not (L[:,h-1::h]!=0).any()
 return L@y, L@B
if __name__=='__main__':
 with ZipFile(sys.argv[1])as z:
  for n,hz in zip(['station','solo','spain','japan'],[10,25,15,30]):
   h=round(hz*.4);folder='station' if n=='station' else 'lab'
   a=np.load(BytesIO(z.read('NC12/'+folder+'/'+n+'.npz')))
   d=np.load(BytesIO(z.read('NC12/data/'+n+'.npz')))
   t=np.load(root/'data/NC15/inputs'/(n+'.npz'))
   xy=a['xy'][d['row']]
   g=np.unique(a['group'],return_inverse=True)[1][d['row']]
   assert np.array_equal(g,t['block']) and np.array_equal(d['side'],t['fold'])
   assert np.array_equal(xy[:,::h],np.concatenate([t['x'],t['y']],1))
   assert np.array_equal(a['pid'][d['row']],d['pid']) and np.array_equal(a['start'][d['row']],d['start'])
   v,A=probe(xy[:,7*h+1:].astype(float),hz)
   print(n,hz,len(xy),4*(3*h-3),np.median(np.linalg.norm(v,axis=-1)),flush=True)
   np.savez_compressed(root/'data/probe'/(n+'.npz'),v=v,A=A,hz=hz)
