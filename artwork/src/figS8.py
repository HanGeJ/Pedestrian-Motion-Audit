"""Supplementary Figure 8. Exact binary three-step construction from Supplementary Note 8."""
from ink import *
from concourse import walk,gradient
from fractions import Fraction as F

a=Paper('S8',1068,'A shared destination gives an exact threshold for optimal speed prediction')
blue='#1C5F9B';brick='#BC4520';jade='#00776B';plum='#774694'
def mid(x,y,txt,s=16,c=I,b=1,at=''):
 a.t(x,y,txt,s,c,b,'m',at)
def right(x,y,txt,s=16,c=I,b=1):
 a.t(x,y,txt,s,c,b,'r')
def leader(points,c=M):a.poly(points,c,1.4)
def flag(x,y,c=I):
 a.l(x,y-32,x,y,c,2)
 a.path(f'M{x} {y-32} q8 -6 16 -2 q5 2 10 -1 v15 q-6 3 -12 1 q-7 -4 -14 2 Z',c,.5,'',c)
def medallion(x,y,t,co=I):
 a.dot(x,y,12,co)
 mid(x,y+5.8,t,15.6,W)
def stepbar(x,y,w,parts):
 for f,g,col,label in parts:
  a.box(x+f*w,y,(g-f)*w,23,col,W,1)
  mid(x+(g+f)*w/2,y+17,label,15.4,W)
def mean_regret(p):
 return max(0,(1-p)*(3*p-1)/(3*p))
def costs(b,p=F(2,5)):
 # Extreme couplings have q=P(middle step moves) equal to 1-2p and 1.
 # Achieve the minimal outer length 1-b by moving first and waiting last.
 return (F(2,3)*(3*p-1)*b,F(2,3)*(1-p)*(1-b))
assert costs(F(3,4))==(F(1,10),)*2
assert mean_regret(F(2,5))==F(1,10)
assert mean_regret(F(1,3))==0
# Panel b. A step moves 1 m with probability p, otherwise the walker stays.
# An alternative covers 30 cm more at first and 30 cm less in the middle.
changes=[[(1-2*prob)*delta for prob,delta in zip((F(1,3),q,F(1,3)),(30,-30,0))]
         for q in [F(1,3),F(1)]]
assert changes==[[10,-10,0],[10,30,0]]
assert [sum(row)/3 for row in changes]==[F(0),F(40,3)]

# a. Each arc links two observations. Its mass is 1/3.
a.h1(4,22,'a','Two ways to pair the same positions in the middle second')
right(1033,22,'Start at 0 m    /    End at 1 m at 3 s',16.2,M,1)
a.t(5,54,'Each link carries 1/3 of the probability',16.2,I)
for x,co,st,txt in [(370,blue,'','Stay in place'),(552,brick,'7 5','Move 1 m')]:
 a.l(x,48,x+38,48,co,4,st)
 a.t(x+49,54,txt,16,co,1)
right(1033,54,'At 1 m after 1 s with probability 1/3',16.1,M,1)
for j in [0,1]:
 x=5+j*520
 a.box(x,71,510,248,gradient(a,'pan'+str(j),['#EDF3F7','#FCFDFE'],65))
 medallion(x+22,94,'AB'[j])
 a.t(x+42,100,['One link changes position','All three links change position'][j],18,I,1)
 for i,xx in enumerate([x+133,x+377]):
  a.clock(xx-21,131,(i+1)/3,M,10)
  mid(xx+9,137,f'{i+1} s',16.3)
  a.l(xx,149,xx,250,G,1.3)
  for z in [0,1]:
   yy=237-z*70
   a.t(xx+(-26 if i==0 else 26),yy+5.7,f'{z} m',16.2,I,1,'s' if i else 'r')
   a.t(xx+(-76 if i==0 else 76),yy+5.7,'2/3' if i==z else '1/3',16,M,0,'s' if i else 'r')
 seq=[(0,0,5,5),(0,1,-6,6),(1,1,-5,-5)] if j==0 else [(0,1,-6,-6),(0,1,6,6),(1,0,0,0)]
 for z0,z1,d0,d1 in seq:
  l=x+133; r=x+377; u=237-70*z0+d0; v=237-70*z1+d1
  d=f'M{l} {u} C{l+90} {u} {r-90} {v} {r} {v}'
  a.path(d,W,10)
  a.path(d,brick if z0!=z1 else blue,4.7,'7 5' if z0!=z1 else '')
  t=.805;off=(1-3*t**2+2*t**3);ar=r-90*3*t*t*(1-t)-154*3*t*(1-t)**2-244*(1-t)**3
  yy=u*off+v*(1-off)
  a.arr(ar-6,yy-(v-u)*.021,ar+6,yy+(v-u)*.021,brick if z0!=z1 else blue,2,10)
 for i,xx in enumerate([x+133,x+377]):
  for z in (0,1):
   a.dot(xx,237-z*70,12.6*(math.sqrt(2) if i==z else 1),I,W,1.5)
   a.dot(xx,237-z*70,3.5,W)
 if j:
  mid(x+255,137,'Returns to 0 m',15.8,brick)
  leader([(x+226,144),(x+201,158),(x+190,172)],brick)
  mid(x+251,257,'Then back to 1 m',15.6,brick)
  leader([(x+323,251),(x+345,251),(x+360,242)],brick)
 a.l(x+12,266,x+498,266,G,1)
 for k in range(3):
  co=brick if j or k==2 else blue
  a.box(x+11+k*17,282,14,19,co)
 a.t(x+72,298,['1/3 move','All move'][j],16.2,I,1)
 a.t(x+206,298,'Median speed',16.3,M)
 right(x+493,299,f'{j} m/s',22,blue if not j else brick)
a.l(4,329,1036,329,H,1.25)

# b. Locus of predicted positions at each second. Offsetting a 30 cm shorter
# middle step requires at least 30 cm of displacement elsewhere.
a.h1(4,356,'b','The destination changes which speeds are optimal')
right(1033,356,'One forecast minimises error under every pairing',16.1,jade,1)
a.l(543,377,543,621,G,1.2)
a.t(6,392,'Predicted position',16.6,I,1)
xs=[66,199,332,465];y0=552;y1=437
for j,xx in enumerate(xs):
 a.l(xx,y1-3,xx,y0+4,G,1.4,'4 4')
 mid(xx,y0+29,['Start','1 s','2 s','3 s'][j],16.1)
for yy,l in [(y0,'0 m'),(y1,'1 m')]:
 right(44,yy+5,l)
 a.l(xs[0],yy,xs[-1],yy,G,1.1)
a.box(199,y1,133,y0-y1,tint(jade,.936))
a.poly([(66,552),(199,552),(332,437),(465,437)],jade,4.3)
a.l(199,552,465,552,brick,3.3,'7 6')
for xx,yy in zip(xs,[552,552,437,437]):a.dot(xx,yy,6.8,jade,W,1.35)
for xx in [332,465]:a.dot(xx,552,6.1,brick,W,1.3,'s')
flag(465,432)
for xx,yy in [(66,552),(199,552),(332,437),(465,437)]:a.dot(xx,yy,2.1,W)
a.l(503,439,503,550,M,1.35)
for yy in [439,550]:a.l(496,yy,510,yy,M,1.45)
right(491,490,'1 m',16.8,brick);right(491,511,'short',16.8,brick)
walk(a,264,495,75,jade,2)
mid(131,537,'Wait',16,jade)
mid(402,423,'Wait',16,jade)
a.t(265,517,'Walk 1 m',16,jade,1)
a.l(8,610,37,610,jade,3.3);a.dot(22,610,5.4,jade,W,.9)
a.t(46,616,'Common optimum',16.3,jade,1)
a.l(224,610,262,610,brick,3,'6 5');a.dot(242,610,5.3,brick,W,.8,'s')
a.t(271,616,'Separate medians under A',16.3,brick,1)
a.t(561,392,'Moving 30 cm in the first step',16.9,I,1)
a.t(561,420,'Step length',15.4,M)
for j,lab in enumerate(['First','Middle','Last']):
 mid(758+109*j,420,lab,15.5,M)
for k,t in enumerate(['Shared optimum','Alternative']):
 y=443+k*34
 a.t(561,y+5,t,15.7,I,1)
 for j,v in enumerate([[0,100,0],[30,70,0]][k]):
  xx=758+109*j
  a.box(xx-49,y-11,98,24,'#E8EFF3')
  if v:a.box(xx-49,y-11,98*v/100,24,tint(jade if j else plum,.63))
  mid(xx,y+6,str(v)+' cm',15.8,I)
a.l(561,502,1032,502,G,1)
a.t(561,526,'Expected speed error, alternative minus optimum (cm/s)',16.1,M,1)
a.box(906,535,126,86,'#EDF3F7')
for j,xx in enumerate([597,700,787,867,969]):
 mid(xx,553,['Pairing','First','Middle','Last','3-step mean'][j],15.7,I if j==4 else M,j==4)
a.l(561,561,1032,561,G,1.2)
for k in [0,1]:
 y=577+30*k
 medallion(597,y,'AB'[k])
 mid(700,y+5.5,fmt(float(changes[k][0]),0),16.8,plum)
 mid(787,y+5.5,fmt(float(changes[k][1]),0),16.8,jade if k==0 else brick)
 mid(867,y+5.5,fmt(float(changes[k][2]),0),16.8,M)
 mid(969,y+5.5,'0  (tie)' if k==0 else fmt(float(sum(changes[k])/3)),17.3,jade if k==0 else brick)
a.l(4,636,1036,636,H,1.25)

# c. The supremum of the excess loss, minimised over feasible step lengths.
a.h1(4,665,'c','A common optimum persists up to 1/3')
a.l(627,647,627,1060,G,1.3)
a.t(6,696,'Minimax regret (cm/s)',16.4,I,1)
a.t(608,696,'Average over all three seconds',15.6,M,0,'r')
def X(p):return 60+1068*p
def Y(r):return 937-11.25*r
a.box(X(0),Y(18),X(1/3)-X(0),Y(0)-Y(18),tint(jade,.95))
a.box(X(1/3),Y(18),X(.5)-X(1/3),Y(0)-Y(18),tint(brick,.95))
a.box(X(.25),Y(18),X(1/3)-X(.25),Y(0)-Y(18),tint(plum,.82))
for v in (0,5,10,15):
 y=Y(v);a.l(X(0),y,X(.5),y,G,1.1)
 right(43,y+5.5,str(v),15.3,M,0)
for p,s in [(0,'0'),(.1,'0.1'),(.2,'0.2'),(.25,'1/4'),(1/3,'1/3'),(.4,'0.4'),(.5,'0.5')]:
 xx=X(p)
 a.l(xx,Y(0)+2,xx,Y(0)+8,M,1.15)
 mid(xx,Y(0)+29,s,16.4,plum if p==.25 else jade if p==1/3 else I,int(p in [1/3,.25]))
a.l(X(0),Y(18),X(0),Y(0),M,1.5)
for p,co in [(.25,plum),(1/3,jade)]:
 a.l(X(p),Y(18),X(p),Y(0),co,1.6,'5 5')
mid((X(0)+X(1/3))/2,Y(18)-9,'Common optimum',17.1,jade)
mid((X(.5)+X(1/3))/2,Y(18)-9,'No shared optimum',16.2,brick)
pts=[(X(p),Y(100*mean_regret(p)))for p in [1/3+i/1200 for i in range(201)]]
a.poly([(X(1/3),Y(0))]+pts+[(X(.5),Y(0))],'none',0,'',gradient(a,'regfill',[tint(brick,.68),tint(brick,.895)],90),True)
a.poly(pts,brick,4.3)
a.l(X(0),Y(0),X(1/3),Y(0),jade,4.3)
a.dot(X(0),Y(0),6.2,W,jade,2.3)
a.dot(X(.5),Y(100/6),6.2,W,brick,2.3)
a.dot(X(1/3),Y(0),7.3,jade,W,1.45)
xx=X(.4);yy=Y(10)
a.l(xx,yy,xx,Y(0),brick,1.6,'4 5')
a.dot(xx,yy,6.8,brick,W,1.45)
right(xx-9,yy-13,'10',17.3,brick)
a.t(82,790,'One local median works',16.7,I,1)
a.t(82,811,'for every pairing',16,M)
a.t(82,846,'Different local medians',16.7,plum,1)
a.t(82,867,'can still give one optimum',16,plum)
a.arr(283,851,361,851,plum,1.7,9)
a.t(82,918,'Zero excess error',15.9,jade,1)
mid(327,996,'Probability of being at 1 m after the first second',16.6,I)
mid(327,1023,'At 2 s the probability is the complement.',15.7,M,0)
mid(327,1054,'Open circles mark the excluded endpoints.',15.2,M,0)

# d. Balancing the exact risks at the two extreme couplings when p=0.40.
a.h1(643,665,'d','When 40% are at 1 m after 1 s')
a.t(644,696,'Mean excess speed error (cm/s)',16.4,I,1)
def U(b):return 686+321*b
def Vv(r):return 937-r*4.93
for v in (0,10,20,30,40):
 y=Vv(v)
 a.l(U(0),y,U(1),y,G,1.1)
 right(673,y+5,str(v),15.3,M,0)
for b,st in [(0,0),(.25,25),(.50,50),(.75,75),(1,100)]:
 xx=U(b);a.l(xx,Vv(0)+2,xx,Vv(0)+8,M,1.15)
 mid(xx,Vv(0)+29,str(st),16.3,brick if b==.75 else I,int(b==.75))
a.l(U(0),Vv(40),U(0),Vv(0),M,1.45)
for l,c,ds in [(0,blue,'6 5'),(1,brick,'')]:
 a.l(U(0),Vv(costs(0)[l]*100),U(1),Vv(costs(1)[l]*100),c,3.45,ds)
a.l(U(.75),Vv(10),U(.75),Vv(0),I,1.45,'4 4')
a.dot(U(.75),Vv(10),7.75,I,W,1.75)
a.t(777,762,'All move',16.4,brick,1)
a.t(777,783,'in the middle',15.6,brick)
leader([(763,768),(742,768),(733,768)],brick)
a.t(700,854,'1/5 move',16,blue,1)
a.t(700,875,'in the middle',15.7,blue)
leader([(759,880),(759,900),(774,918)],blue)
right(1016,824,'10 cm/s',16.6,I)
leader([(982,831),(936,882)],I)
mid(848,996,'Length of middle step (cm)',16.6,I)
stepbar(668,1010,344,[(0,.25,plum,'25 cm'),(.25,1,jade,'75 cm in the middle')])
mid(840,1056,'One compromise ends with a pause',15.8,I)
a.end()
