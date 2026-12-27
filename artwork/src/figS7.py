"""Supplementary Figure 7. An analytical example for the finite-menu construction."""
from fractions import Fraction as F
from ink import *

# All other time points are the same for both forecasts and both populations.
# The y offsets in the diagram are physical distances relative to the line
# from x to y. Trial paths visit (+h,+h), (-h,-h), (+h,-h), (-h,+h).
d,h,tau=F(4,5),F(3,10),F(1)
up=F(4,5)
connect=[(h,h),(-h,-h),(h,-h),(-h,h)]
assert d*d+(2*h)**2==1
v=[d/tau,1/tau]
midpoint=sum(v)/2
assert midpoint==F(9,10) and (v[1]-v[0])/2==F(1,10)
def dist(pair,q):
 return sum(abs(x-q) for x in pair)
scores=[(dist(pair,0),dist(pair,up)) for pair in connect]
assert all(a==F(3,5) and a<b for a,b in scores)
assert [b for a,b in scores]==[1,F(11,5),F(8,5),F(8,5)]
a=Paper('S7',789,'A fixed pair of forecasts can miss a change in walking speed')
blue='#195F9F'; brick='#BC4520'; sea='#006C64'; plum='#744699'
def mid(x,y,l,size=16,co=I,b=1,attr=''):
 a.t(x,y,l,size,co,b,'m',attr)
def end(x,y,l,size=16,co=I,b=1):
 a.t(x,y,l,size,co,b,'r')
def tag(x,y,l,co):
 a.dot(x,y,12,co)
 mid(x,y+5.5,l,15.7,W,1)
def marker(x,y,co,sz=10.3,shape='o'):
 a.dot(x,y,sz,co,W,1.6,shape)
 a.dot(x,y,sz*.29,W)
def rotated_label(x,y,txt,co,angle):
 a.a(f'<g transform="translate({x} {y}) rotate({angle:.3f})">')
 mid(0,-10,txt,16.8,co)
 a.a('</g>')
def link(x,u,y,w,co,dash='',lw=4,tip=12):
 dx=y-x;dy=w-u;length=math.hypot(dx,dy)
 def step(t):return (x+dx*t,u+dy*t)
 a.l(x,u,y,w,W,lw+6)
 a.l(x,u,y,w,co,lw,dash)
 a.arr(*step(.81),*step(.81+(tip+1)/length),co,lw*.62,tip)
def bracket(x,y,x1,y1,col=M):
 a.l(x,y,x1,y1,col,1.4)
 for u,w in [(x,y),(x1,y1)]:
  if x1==x:a.l(u-4.5,w,u+4.5,w,col,1.45)
  else:a.l(u,w-4.5,u,w+4.5,col,1.45)
# The scale is equal on the two spatial axes. The horizontal separation
# corresponds to 0.80 m and the vertical separation to 0.60 m.
for g in (0,1):
 k=524*g
 c=[blue,brick][g];dash=['','8 5'][g]
 a.h1(k+4,22,'ab'[g],['Parallel walks','Crossed walks'][g])
 end(k+507,22,'Two equally likely walks',16.2,M,0)
 a.box(k+4,39,507,310,tint(c,.956))
 xx=[k+138,k+378]; z=216
 for j,x in enumerate(xx):
  a.clock(x-49,62,[.33,.66][j],M,10.5)
  a.t(x-30,68,['Earlier','1 s later'][j],17,I,1)
  a.l(x,85,x,321,H,1.45,'4 5')
  for s in (-1,1):
   yy=z+90*s
   a.t(x+(21 if j else -21),yy+5.5,'1/2',16.6,I,1,'s' if j else 'r')
  a.dot(x,z,4.6,M,W,1.1)
  a.t(x+(15 if j else -15),z+5.5,'xy'[j],17.4,I,1,'s' if j else 'r','font-style="italic"')
 a.l(xx[0]+5,z,xx[1]-5,z,H,1.45,'5 5')
 a.poly([(xx[0],z-11),(xx[0]+11,z-11),(xx[0]+11,z)],H,1.5)
 bracket(k+67,z-90,k+67,z)
 a.l(k+72,z,k+100,z,H,1.2,'3 3')
 mid(k+35,z-49,'0.30',16.4,M)
 mid(k+35,z-29,'m',15.9,M,0)
 if g:
  mid(k+258,110,'Same locations',16.4,M,1)
  mid(k+258,130,'as in a',16.0,M,0)
  bracket(k+461,z-90,k+461,z+90)
 else:
  mid(k+258,z+23,'Centre line',15.7,M,0)
  bracket(xx[0],z-30,xx[1],z-30)
  mid(k+258,z-37,'0.80 m',16.3,M)
 for j in (0,1):
  u=z-90+180*j;w=z-90+180*(j^g)
  link(xx[0],u,xx[1],w,c,dash,4.1,13)
 for j in (0,1):
  u=z-90+180*j;w=z-90+180*(j^g)
  for i,(x,yy) in enumerate(zip(xx,[u,w])):
   marker(x,yy,c,10.9,['o','s'][j])
 if g:
  a.box(k+428,z-16,70,32,tint(c,.956))
  mid(k+462,z+6,'0.60 m',16.3,M)
  rotated_label(k+177,z+55,'1.00 m',c,-math.degrees(math.atan(.75)))
  rotated_label(k+340,z+57,'1.00 m',c,math.degrees(math.atan(.75)))
 else:
  for s in (-1,1):mid(k+258,z+90*s-10,'0.80 m',17,c)
 a.box(k+4,349,507,43,tint(c,.874))
 a.l(k+21,370,k+64,370,c,3.6,dash)
 a.t(k+79,376,'Speed of either walk over 1 s',17,I)
 end(k+490,378,f'{float(v[g]):.2f} m/s',22,c)
a.l(4,408,1036,408,H,1.5)
a.l(520,424,520,779,G,1.35)

# Each score here is a sum, before dividing by the total number of forecast times.
a.h1(4,438,'c','One forecast is closer for all four walks')
for j,(text,co,shape) in enumerate([('A follows the centre line',sea,'o'),
                                   ('B lies 0.80 m above A',plum,'d')]):
 x=[16,278][j]
 marker(x,468,co,8.5,shape)
 a.t(x+15,474,text,16.5,co,1)
a.t(5,505,'Sum of position errors at the two times (m)',16.4,I,1)
X=lambda z:160+140*float(z)
for i in (0,2,4):
 x=X(i/2)
 a.l(x,519,x,682,G,1.25)
 mid(x,706,f'{i/2:g}',15.8,M,0)
for j,((p,q),(r,s)) in enumerate(zip(connect,scores)):
 yy=537+j*42
 g=j//2
 co=[blue,brick][g]
 shape=['o','s'][j%2]
 u=yy-(9 if p>0 else -9);w=yy-(9 if q>0 else -9)
 for x in (32,106):
  for off in (-9,9):a.dot(x,yy+off,4.5,G)
 a.l(32,u,106,w,co,2.65,'5 4' if g else '')
 for x,z in ((32,u),(106,w)):marker(x,z,co,6.5,shape)
 a.l(X(r),yy,X(s),yy,H,2.9)
 for value,col,sh in [(r,sea,'o'),(s,plum,'d')]:
  marker(X(value),yy,col,8.7,sh)
  a.t(X(value)+(-15 if sh=='o' else 15),yy+6,f'{float(value):.2f}',16.1,col,1,'r' if sh=='o' else 's')
a.l(4,600,507,600,G,1.3)
a.l(X(0),682,X(2.2),682,M,1.45)
a.box(4,728,504,51,tint(sea,.929))
mid(256,749,'Forecast A wins under either pairing.',16.6,sea)
mid(256,770,'Both forecasts match every other position.',16.2,I,0)

# One-step absolute loss. A single speed is chosen before learning the pairing.
a.h1(534,438,'d','The preferred speed depends on the pairing')
a.t(536,474,'Absolute speed error in this interval (m/s)',16.4,I,1)
Y=lambda x:678-570*float(x)
X=lambda x:596+(float(x)-.7)*985
for u in [0,.1,.2,.3]:
 y=Y(u)
 a.l(X(.7),y,X(1.1),y,G,1.2)
 end(581,y+5.5,f'{u:.1f}',15.8,M,0)
a.l(X(.7),Y(.3),X(.7),Y(0),M,1.45)
a.l(X(.7),Y(0),X(1.1),Y(0),M,1.45)
for u in [.7,.8,.9,1,1.1]:
 x=X(u)
 a.l(x,Y(0),x,Y(0)+5,M,1.45)
 mid(x,Y(0)+26,f'{u:.1f}',16.0,I if u==.9 else M,u==.9)
for k,vv in enumerate(v):
 co=[blue,brick][k];dash=['','8 5'][k]
 a.poly([(X(s),Y(abs(float(vv)-s)))for s in (.7,float(vv),1.1)],co,3.65,dash)
 a.dot(X(vv),Y(0),5.8,W,co,2.65)
a.l(X(.9),Y(.1),X(.9),Y(0),I,1.5,'4 4')
marker(X(.9),Y(.1),I,8.7)
a.t(661,521,'Crossed',16.2,brick,1)
end(919,521,'Parallel',16.2,blue)
a.poly([(691,527),(691,540),(670,550)],brick,1.45)
a.poly([(889,527),(889,540),(914,550)],blue,1.45)
mid(X(.9),575,'0.10 m/s',16.8,I)
a.l(X(.9),585,X(.9),609,I,1.4)
mid(793,731,'Predicted speed (m/s)',16.8,I)
a.box(535,746,500,33,P)
mid(785,768,'A speed of 0.90 m/s minimises the worst error.',16.2,I)
a.end()
