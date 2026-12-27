"""Exact finite bounds and binary examples."""
from fractions import Fraction as F
from itertools import permutations
# Supplementary Theorem 1. Exact upper bound over extremal transports.
U=[-2,-2,0,1,1]
B=[-2,-2,-1,1,1]
def loss(s,z):return sum(abs(F(x)-z)for x in s)/5
def excess(b,z):
    D=sorted(x-y for x,y in zip(U,b))
    return loss(D,z)-loss(D,D[2])
for x in U:
    for y in B:
        assert (x>=0 and y<0) <= (x>y)
        assert (x<y)+(x<=y) <= (x<1)+(y>-2)
perms=set(permutations(B))
assert len(perms)==30
upper=max(excess(b,F(1,2)) for b in perms)
assert upper==F(3,10)
i,ii=B,[1,1,-1,-2,-2]
left,right=[-1,1,1,-2,-2],[1,1,-2,-2,-1]
assert excess(i,F(1,4))==excess(ii,F(1,4))==F(3,20)
assert excess(left,F(1,2))==excess(right,F(1,2))==upper
print("Supplementary Theorem 1. 30 extreme assignments. Pair and full family in cm/s:",float(F(3,20)*5/2),float(upper*5/2))
def offsets(a,b,c):
    knots=[0,a,b,c,0]
    return [F((3-j)*x+j*y,3)for x,y in zip(knots,knots[1:])for j in [1,2,3]]
P=[offsets(-12,-12,-12),offsets(0,-6,0),offsets(6,6,6)]
Q=[row.copy() for row in P]
Q[0][5],Q[2][5]=Q[2][5],Q[0][5]
w=[2,1,2]
for k in range(12):
    assert sorted((x[k],m) for x,m in zip(P,w))==sorted((x[k],m)for x,m in zip(Q,w))
def ade(x,y):return sum(abs(a-b)for a,b in zip(x,y))/12
def score(L):return sum(m*min(ade(x,P[0]),ade(x,P[2]))for m,x in zip(w,L))/5
assert (score(P),score(Q))==(F(6,5),F(12,5))
print("Two-candidate minADE, cm:",float(score(P)),float(score(Q)))
p=F(2,5);a=3*p-1;b=(1-p)/(2*p)
assert b==F(3,4) and 2*a*b/3==2*(1-p)*(1-b)/3==F(1,10)
print("Supplementary Corollary 1. At p = 0.4, b and V:",float(b),float(2*a*b/3))
# Exact identities for the bounded-return extension (p=2/5) and the example in Fig. S7.
for rho,b0,reg in [(0,0,0),(F(1,10),0,0),(F(1,5),F(1,2),F(1,15)),(F(2,5),F(3,4),F(1,10))]:
    p=F(2,5)
    A=max(0,3*p-1)
    B=max(0,1-3*p+2*rho)
    assert B/(A+B)==b0
    assert F(2,3)*A*B/(A+B)==reg
    for r in (0,rho):
        joint=[(0,0,p-r),(0,1,1-2*p+r),(1,0,r),(1,1,p-r)]
        assert sum(m*min(x+y,2-x-y)for x,y,m in joint)==1-2*p+2*r
d,h=F(4,5),F(3,10)
assert d*d+4*h*h==1
assert (1-d)/2==F(1,10)
assert [abs(x)+abs(y) for x,y in [(h,h),(-h,-h),(h,-h),(-h,h)]]==[F(3,5)]*4
assert [abs(d-x)+abs(d-y) for x,y in [(h,h),(-h,-h),(h,-h),(-h,h)]]==[1,F(11,5),F(8,5),F(8,5)]
for seq,mae,correct in [([99,101]*2,21,0),([150,50]*2,30,3)]:
    truth=[120,80]*2
    assert sum(seq)==sum(truth)==400
    assert all(abs(x-y)==mae for x,y in zip(seq,truth))
    assert sum((seq[j]-seq[j-1])*(truth[j]-truth[j-1])>0 for j in range(1,4))==correct
assert all(sum(wi*ade(y,P[2])for wi,y in zip(w,law))/5==F(33,5)for law in [P,Q])
print("The return cap, Fig. 1 single forecasts and Supplementary Fig. 7 agree with the analytical examples.")
