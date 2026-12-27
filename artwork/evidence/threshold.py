"""Check the probability bounds, two-candidate score and arrival threshold."""
from fractions import Fraction as F
from theorem import P, Q, weights

# Supplementary Theorem 1, upper bound. Verify the event inclusions on the entire support.
u = {-2:F(2,5), 0:F(1,5), 1:F(2,5)}
b = {-2:F(2,5), -1:F(1,5), 1:F(2,5)}
for x in u:
    for y in b:
        assert (x == -2) <= (x <= y)
        assert (x >= 0 and y < 0) <= (x > y)
        assert int(x < y) + int(x <= y) <= int(x < 1) + int(y > -2)
assert sum(u[x] for x in u if x>=0) + sum(b[y] for y in b if y<0) - 1 == F(1,5)
assert u[-2] == F(2,5)
assert (1-u[1]) + (1-b[-2]) == F(6,5)
print('Supplementary Theorem 1. Support inclusions and probability bounds verified.')

def ade(x,y):
    return 100*sum(abs(x[j]-y[j]) for j in range(1,13))/12

# The same two candidate paths for both laws. Units in cm.
def distances(paths):
    return [[ade(y, x) for x in (P[0],P[2])] for y in paths]
assert distances(P)[1] == [F(15,2),6]
assert distances(Q) == [[F(3,2),12],[F(15,2),6],[12,F(3,2)]]
for i in (0,1):
    assert len({sum(w*d[i] for w,d in zip(weights,distances(law))) for law in (P,Q)})==1
scores=[sum(w*min(d) for w,d in zip(weights,distances(law))) for law in (P,Q)]
assert scores == [F(6,5),F(12,5)]
print('Figure 1. Expected minADE for two candidates = 1.20 and 2.40 cm.')

def regret(p):
    assert 0<p<F(1,2)
    slope = (1-2*p)+(2*(1-2*p)-1)
    assert slope == 2-6*p
    if slope >= 0:
        return F(1), F(0)
    mid = (1-p)/(2*p)
    worst = (6*p-2)*mid/3
    assert worst == 2*(1-p)*(1-mid)/3 == (1-p)*(3*p-1)/(3*p)
    return mid,worst

assert 1-2*F(1,4)==F(1,2)
assert regret(F(1,3)) == (1,0)
assert regret(F(2,5)) == (F(3,4),F(1,10))
print('Supplementary Figure 8. Local and global thresholds = 1/4, 1/3. At p=2/5, 75 cm and 10 cm/s.')

