"""Exact observation intervals for the smooth construction. No empirical inputs."""
from ink import *
from concourse import walk,gradient
a=Paper('B1',510,'The speed interval determines which positions have to be paired')
L='#285D97';R='#B8492B';C='#007966';H1='#6D54A3'
a.h1(4,23,'a','Two smooth position offsets meet at a fixed point')
a.t(1033,22,'Analytical walks   /   1.2–2.4 s',15.9,M,1,'r')
def X(u):return 196+612*u
def Y(u):return 208-110*cos(pi*u)**4
a.t(5,108,'Weight of',16,I,1);a.t(5,128,'each offset',16,I,1)
for t,st in [(0,'1'),(1,'0')]:
 yy=98+110*t;a.l(X(0),yy,X(1),yy,G,1);a.t(X(0)-15,yy+5,st,16,I,0,'r')
for v in (0,1/3,.5,2/3,1):
 a.l(X(v),95 if v in (0,1,.5) else Y(v),X(v),480,H if v==.5 else G,1.65 if v==.5 else 1.3,'4 4')
for q,c,st in [(0,L,'First offset'),(1,R,'Next offset')]:
 p=[(X((i/140+q)/2),Y((i/140+q)/2))for i in range(141)]
 a.poly([(p[0][0],208)]+p+[(p[-1][0],208)],'none',0,'',gradient(a,'offset'+str(q),[tint(c,.58),tint(c,.91)],90),True)
 a.poly(p,c,3.4)
 a.t(293 if q==0 else 707,80,st,17.5,c,1,'m')
a.t(502,62,'The offsets vanish',16.6,I,1,'m')
a.t(502,83,'where the pulses meet',15,M,0,'m')
a.arr(502,93,502,194,I,1.65,8,'3 5')
for v,k,c,t in [(0,0,L,'1.2'),(1/3,0,L,'1.6'),(.5,1,I,'1.8'),(2/3,0,R,'2.0'),(1,2,R,'2.4')]:
 a.dot(X(v),Y(v),5.7,c,W,1.1)
 a.box(X(v)-15,219,30,18,W)
 a.t(X(v),234,t,16.5,I,1,'m')
a.t(6,234,'Time (s)',16,I,1)
for u in [1/3,2/3]:
 x=X(u);off=-19 if u<.5 else 19
 a.poly([(x,Y(u)-9),(x+off,135),(x+off*1.4,135)],M,1.35)
 a.t(x+off*1.65,140,'1/16',15.3,M,1,'r' if u<.5 else 's')
# A schematic of the three possible offsets, with the common contact at the centre.
walk(a,66,82,47,C,0)
a.arr(38,87,118,87,I,1.6,7)
a.t(843,66,'Possible positions',16,I,1);a.t(843,85,'relative to steady travel',14.9,M)
for yy in [112,145,178]:a.l(844,yy,1027,yy,G,.95,'3 5')
for j,(aa,bb,col) in enumerate([(-2,-2,L),(0,-1,T),(1,1,R)]):
 def sc(u):return (845+178*u,141-22*((aa if u<.5 else bb)*cos(pi*u)**4))
 a.poly([sc(i/120) for i in range(121)],col,2.1)
 for u in [0,1]:a.dot(*sc(u),4.6,col,W,.85)
a.dot(*sc(.5),5,I,W,1);a.t(934,210,'Three example walks',15.2,M,0,'m')
a.l(4,253,1036,253,H)
a.box(4,256,1023,31,W)
a.h1(4,277,'b','Only intervals that cross the join depend on both offsets')
a.t(1030,277,'Minimax regret (cm/s)',16,I,1,'r')
for ix,n in enumerate([1,2,3]):
 y=322+67*ix
 a.clock(23,y,1.0/n,I,14)
 a.t(54,y+6,['1.2 s','0.6 s','0.4 s'][ix],18.5,I,1)
 for j in range(n):
  l,r=j/n,(j+1)/n
  co=H1 if l<.5<r else L if r<=.5 else R
  a.l(X(l),y,X(r),y,co,5)
  z='Both offsets' if co==H1 else 'First only' if co==L else 'Next only'
  a.box((X(l)+X(r))/2-54,y-26,108,20,W)
  a.t((X(l)+X(r))/2,y-11,z,16,co,1,'m')
 for j in range(n+1):
  u=j/n
  a.dot(X(u),y,7.4,L if u<.5 else R if u>.5 else W,I if u==.5 else W,2)
 a.t(1026,y+5,['0.750','0','0.046875'][ix],21.6,H1 if n%2 else I,1,'r')
 a.t(1026,y+25,['Original interval','No ambiguity','One sixteenth'][ix],15.2,M,0,'r')
a.t(5,500,'The same walks under three partitions. The middle 0.4 s interval crosses the join at 1.8 s.',16,I,1)
a.end()

