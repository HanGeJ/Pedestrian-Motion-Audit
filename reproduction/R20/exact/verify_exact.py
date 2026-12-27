"""Verify exact-arm arrays and recover independent R18 reference values.
No scores are used to make any new decisions here. Archived R18 decisions are read as fixed.
"""
from pathlib import Path
import csv,os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
P=Path(__file__).resolve().parent
def records(name):
 with (P/'checks'/(name+'.csv')).open()as h:return list(csv.DictReader(h))
old=records('extra_choices')
terrace=np.load(P/'r18/data/NC14/data/terrace1_main_std.npz')
windows=terrace['window'];wm=1/np.bincount(windows)[windows]
assert len(windows)==660 and abs(wm.sum()-528)<1e-8
domains=['station','solo','spain','japan']
print('Checking arrays, common actions, training folds and independent R18 values.')
keys=['best','lock','motion']
worst=0.
for n in domains:
 a=np.load(P/f'r18/data/NC15/inputs/{n}.npz')
 f=a['fold'];bl=a['block']
 def fold(k,i,s):
  with np.load(P/f'scores/{n}_{k}_{i}_{s}.npz')as h:return dict(h)
 def validation(k,i,s):
  with np.load(P/f'scores/{n}_{k}_{i}_{s}.npz')as h:return h['idx']
 def evaluate(q,prefix,labels,wei):
  out=[]
  for key in labels:
   z=q[prefix+key]
   if z.ndim==2:
    assert z.shape[1]==18
    z=z[:,idx]
   else:z=np.tile(z[:,None],(1,3))
   if key in ('locked_ade','ade'):z=z*100
   out.append((z*wei[:,None]).sum(0))
  return np.vstack(out)
 totals=[];external=[]
 for k in (0,1):
  choices=next(row for row in old if row['domain']==n and row['fold']==str(k))
  for s in (42,43,44):
   q=fold(k,-1,s)
   np.testing.assert_array_equal(q['idx'],np.flatnonzero(f==k))
   np.testing.assert_array_equal(q['block'],bl[q['idx']])
   valid=[validation(k,i,s)for i in (0,1)]
   np.testing.assert_array_equal(np.sort(np.concatenate(valid)),np.flatnonzero(f!=k))
   assert not set(bl[valid[0]])&set(bl[valid[1]])
   assert ((q['action']>=0)&(q['action']<20)).all()
   assert (q['locked_ade']+1.e-10>=q['ade']).all()
   assert (q['locked_motion']+1.e-10>=q['motion']).all()
   # FDE is stored once per window. It is common to all 18 completions.
   assert q['locked_fde'].shape==q['idx'].shape
   idx=[q['methods'].tolist().index(choices[x])for x in keys]
   totals.append(evaluate(q,'',['locked_ade','turn','speed','vector','cnt','ade'],np.ones(len(q['idx']))))
   for v in ('c0_','c1_'):
    external.append(evaluate(q,v,['locked_ade','turn','speed','vector','cnt'],wm))
 for source,rows,count,fields in [('motion_test',totals,len(f)*3,['score','score_turn','score_speed','score_velocity','cnt','minADE']),('terrace',external,528*12,['ADE','turn','speed','velocity','cnt'])]:
  t=sum(rows)
  for i,field in enumerate(fields):
   if i==4:continue
   estimate=t[i]/(t[4]if i==1 else count)
   ref=next(row for row in records(source) if row['domain']==n and row['metric']==field and row.get('view','opposite')=='opposite')
   values=np.array([float(ref[key])for key in keys])
   worst=max(worst,abs(estimate-values).max())
   np.testing.assert_allclose(estimate,values,atol=1e-8,rtol=0)
print('PASS. All 72 split arrays, 108 archived R18 aggregate values, largest absolute error:',worst)
