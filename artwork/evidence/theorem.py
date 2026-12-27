"""Check the finite identities in Fig. 1b–e and Supplementary Theorem 1 (Supplementary Note 6) using rational numbers.
No models, observations or sampling. The general arguments appear in Methods and Supplementary Note 6.
"""
from fractions import Fraction as F
from collections import defaultdict
weights=(F(2,5),F(1,5),F(2,5))
offsets=((-12,-12,-12),(0,-6,0),(6,6,6))
def walk(offset):
    z=[0,*offset,0]
    x=[F(0)]
    for i in range(4):
        for j in range(1,4):
            x.append(F(40*(3*i+j),100)+F((3-j)*z[i]+j*z[i+1],300))
    assert x[-1]==F(24,5)
    return x
P=[walk(z)for z in offsets]
Q=[z.copy()for z in P]
Q[0][6],Q[2][6]=Q[2][6],Q[0][6]
def pmf(x):
    d=defaultdict(F)
    for z,w in zip(x,weights): d[z]+=w
    return d
def median(x):
    hits=[u for u in set(x) if sum(w for k,w in pmf(x).items() if k<u)<F(1,2)
            and sum(w for k,w in pmf(x).items() if k>u)<F(1,2)]
    assert len(hits)==1
    return hits[0]
for p,q in zip(zip(*P),zip(*Q)):
    assert pmf(p)==pmf(q)
assert min(b-a for p in P+Q for a,b in zip(p,p[1:]))==F(11,50)
times=[F(k,15) for k in range(1,18) if k%6]
mu=sum(times)/len(times)
den=sum((t-mu)**2 for t in times)
def fit(x):
    def interp(t):
        z=t*F(5,2)
        j=int(z)
        return x[j]+(z-j)*(x[j+1]-x[j])
    return sum((t-mu)*interp(t) for t in times)/den
assert fit([0,0,0,1])==F(25,39)
def secant(x):return (x[-1]-x[0])*F(5,6)
def segments(path,M):return [M(path[t:t+4]) for t in range(0,12,3)]
def risk(v,s):
    return sum(w*sum(abs(x-y)for x,y in zip(z,s))/4 for z,w in zip(v,weights))
for M,b in [(secant,F(3,20)),(fit,F(3,26))]:
    h=F(1,20)
    for i,law in enumerate([P,Q]):
        v=[segments(p,M)for p in law]
        opt=[median(z) for z in zip(*v)]
        assert opt==[1,1-i*h,1+i*h,1]
        assert v[0][1]==1+i*b and v[0][2]==1-i*b
        excess=risk(v,[1,1-h/4,1+h/4,1])-risk(v,opt)
        assert excess==F(3,800)
        assert risk(v,segments(P[1],M))-risk(v,opt)==[F(3,200),0][i]
        print(M.__name__,i+1, 'speed medians', list(map(float,opt)), 'compromise excess',excess)
assert F(1,4)*F(3,5)-F(3,4)*F(1,5)==0
print('PASS')

