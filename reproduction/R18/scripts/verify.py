"""Check linked results, references and the pencil-and-paper identity."""
from pathlib import Path
import pandas as pd,numpy as np
P=Path(__file__).resolve().parents[1]
def csv(s):return pd.read_csv(P/(s+'.csv'))
def read(t,**kw):
 for k,v in kw.items():t=t[t[k]==v]
 assert len(t)==1
 return t.iloc[0]
U=csv('results/intervals');M=csv('results/metrics');C=csv('results/choices')
G=csv('results/groups');I=csv('results/interaction');Z=csv('opt/deploy_summary')
assert len(G)==290 and G.n.sum()==21573 and len(C)==8
assert (C.test_turn_adv<0).sum()==8 and (C.test_lock_adv>0).sum()==6
assert len(csv('qc/banks_checked'))==72
assert len(csv('results/terrace_ID'))==144
for n in G.domain.unique():
 def metric(method):return read(M,domain=n,method=method,policy='score')
 def get(k):return read(U,domain=n,contrast=k).estimate
 def comp(k):return read(I,domain=n,contrast=k).estimate
 a,b=metric('best'),metric('lock')
 np.testing.assert_allclose([a.ADE-b.ADE,a.turn-b.turn,metric('R13').ADE-metric('D24').ADE],[get(k)for k in ('dADE','dTurn','Gain')],atol=1e-8)
 np.testing.assert_allclose(comp('decision_rad')+comp('decision_cross'),get('dADE'),atol=2.e-6)
 for tag in ('D6','D24','P6'):
  for key in ('ADE','turn','speed','velocity'):
   np.testing.assert_allclose(metric(tag)[key],read(Z,dataset=n,selector='score',metric=key)[tag],atol=3.e-5)
 for pol in ('exact','primary'):
  y=read(M,domain=n,method='D24',policy={'primary':'score','exact':'exact'}[pol]).ADE
  np.testing.assert_allclose(read(csv('mix/summary'),domain=n,method='Step13',arm=pol).D24,y,atol=1e-6)
for name in ['opt/switch_intervals','opt/deploy_width']:
 assert csv(name).sim_hi.max()<1
print('PASS: 72 banks, 290 groups, 21573 windows, 8 paired decisions, 4 motion probes, ADE identity, width and rule controls.')
