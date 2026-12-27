"""Cross-check decisions and aggregate gains independently of the bootstrap implementation."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, pandas as pd
from pathlib import Path
P=Path(__file__).resolve().parents[1];t=P/'tables'
load=lambda x:pd.read_csv(t/(x+'.csv'),dtype={'seed':str})
d,v,g,r,seed=[load(x)for x in ['decisions','validation','groups','results','seeds']]
assert len(d)==16 and len(r)==160 and len(v)==288 and len(g)==3036
keys=['menu','domain','fold','seed']
choices=d.set_index(keys)
for key,a in v.groupby(keys):
 z=choices.loc[key];base=a.loc[a.ade.idxmin()];f=base.locked_fde
 win=a.loc[a.motion.idxmin()]
 assert z.eligible==18 and len(a)==18 and a.locked_fde.nunique()==1
 assert (base.model,win.model)==(z.baseline,z.winner)
for tag in ['common18','index18']:
 col='best'if tag=='common18'else 'lock'
 q=pd.read_csv(P/'evidence/bank/choices.csv').set_index(['domain','fold'])
 u=d[d.menu==tag].set_index(['domain','fold'])
 assert q[col].equals(u.baseline)
 assert (r[(r.menu==tag)&(r.metric=='locked_fde')].gain==0).all()
 assert (g.loc[g.menu==tag,'a_locked_fde']==g.loc[g.menu==tag,'b_locked_fde']).all()
for z in r.itertuples():
 s=seed[(seed.menu==z.menu)&(seed.domain==z.domain)&(seed.view==z.view)]
 np.testing.assert_allclose(s[z.metric].mean(),z.gain,atol=1e-9)
 np.testing.assert_allclose(z.base-z.selected,z.gain,atol=1e-9)
 if z.view==1:assert z.groups==9 and (z.metric=='turn'or z.n==528)
 if z.view in (0,1) and z.metric in ('turn','vector','speed'):
  assert z.simlo<=z.gain+1e-12<=z.simhi+2e-12
k=pd.read_csv(P/'exact/audit.csv')
assert len(k)==72 and k.max_endpoint_error.max()==0
# Numeric links between article and archived arrays
x=pd.read_csv(P/'evidence/bank/interaction.csv').query('domain=="spain"').set_index('contrast').estimate
assert abs(x.decision_raw-x.decision_rad-x.decision_cross)<1.e-10
h=pd.read_csv(P/'evidence/review/bounds.csv');assert h.N.sum()==103813 and (h.hull_minus_D24_lo>0).sum()==2
p=pd.read_csv(P/'evidence/bank/extra_intervals.csv').query("family=='policy'");assert len(p)==20
print('PASS. 16 decision pairs, 160 grouped outcomes, 72 common endpoint banks and reference records.')
