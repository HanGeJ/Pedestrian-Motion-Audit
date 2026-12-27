"""Verify the finite coupling witnesses and forecast losses using rational numbers."""
from fractions import Fraction as F
from collections import Counter
from statistics import median,mean
if not __debug__: raise RuntimeError("Assertions must be active")
def lin(k):
    z=(0,)+k+(0,)
    return [F(2*i,5)+F((3-j)*z[a]+j*z[a+1],50)
            for a in range(4) for j in range(1,4) for i in [3*a+j]]
def grid(a,b):
    u=lin((a,(-1 if a==0 else a),a))
    u[5]=F(12,5)+F(3*b,50)
    assert min(x-y for x,y in zip(u,[0]+u))>=F(22,100)
    return u
A=[-2,-2,0,1,1]
pairs=dict(I=[-2,-2,-1,1,1],II=[1,1,-1,-2,-2],L=[-1,1,1,-2,-2],R=[1,1,-2,-2,-1])
def marginals(bs):return [Counter(t) for t in zip(*(grid(a,b) for a,b in zip(A,bs)))]
h=F(1,20)
def regret(bs,q):
    z=[a-b for a,b in zip(A,bs)]
    def loss(m):return sum(abs(m-x) for x in z)*h/10
    return loss(q)-loss(median(z))
for i,bs in pairs.items():
    assert marginals(bs)==marginals(pairs['I'])
    z=[a-b for a,b in zip(A,bs)]
    print(i,'scaled offsets',z,'median',median(z),'regret at 1/4 and 1/2',regret(bs,F(1,4)),regret(bs,F(1,2)))
for key in ('I','II'): assert regret(pairs[key],F(1,4))==F(3,800)
for key in ('L','R'): assert regret(pairs[key],F(1,2))==F(3,400)
assert regret(pairs['R'],F(1,4))==F(7,800)
assert max(regret(pairs[k],1) for k in ('I','II'))==F(3,200)
# Exact upper bound cross-check via the Birkhoff reduction in Supplementary Note 8.
from itertools import permutations
all_pairs=sorted(set(permutations(pairs['I'])))
assert len(all_pairs)==30
assert max(regret(b,F(1,2)) for b in all_pairs)==F(3,400)
# Least squares on the retained Spanish time points
ticks=[i for i in range(1,18) if i not in (6,12)]
weights=[sum(F((i-9)*max(0,min(6,i-6*j)),sum((u-9)**2 for u in ticks)) for i in ticks) for j in range(3)]
assert weights==[F(10,39),F(19,39),F(10,39)]
assert weights[0]*F(18,100)/F(2,5)==F(3,26)
# Proposition 1, p=.4. Speeds in 0.1 m/s, positions in m.
def walk(v):
    v12=[s for s in v for _ in range(3)]
    return [sum(F(s,25) for s in v12[:i]) for i in range(1,13)]
Y0,Y1,Y2,B=[(6,10,10,14),(10,8,12,10),(12,10,10,8),(10,10,10,10)]
atoms=[Y0,Y0,Y1,Y2,Y2]
offsets=[walk(Y2)[i]-walk(B)[i] for i in (2,5,8)]
assert offsets==[F(6,25)]*3
print('Y+ interior offsets',offsets)
def mae(x,y):return mean(abs(u-v) for u,v in zip(x,y))
for p,r,s in [(Y1,216,200),(B,228,140)]:
    assert mean(mae(walk(p),walk(y)) for y in atoms)==F(r,1000)
    assert mean(F(mae(p,y),10) for y in atoms)==F(s,1000)
print("Algebra checked.")
