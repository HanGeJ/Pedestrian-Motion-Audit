"""Figure 6. Data panels read unrounded archived contrasts. The two plazas are diagrams."""
from ink import *
from poses import person
# Here colour denotes the validation score. Policy icons and method names
# remain independent encodings. The palette is distinct from rule vs D24.
B,O='#264E86','#A82B5A'
a=Paper(6,1042,'The validation policy can reverse the speed ranking')
a.a('<desc>Two validation policies select among the same eighteen methods. Circles and squares in a and b identify the validation score, with each method named directly. Panel c presents the two group sources on one scale with simultaneous intervals for each validation policy.</desc>')
F=data('Fig6b')
def val(m,view,src='spain',metric='speed'):
 return next(q for q in F if q['menu']==['common18','index18'][m] and q['domain']==src and int(q['view'])==view and q['metric']==metric)
A=data('Fig6a')
assert len(A)==16 and len(F)==128
assert {q['menu'] for q in A} == {q['menu'] for q in F} == {'common18','index18'}
def name(m,k):
 rows=[q for q in A if q['domain']=='spain' and q['menu']==['common18','index18'][m]]
 assert len(rows)==2 and all(int(q['eligible'])==18 for q in rows)
 x=set(q[['baseline','winner'][k]] for q in rows)
 assert len(x)==1
 n=x.pop()
 return {'Bjerk':'Minimum jerk','Varc':'Variable-speed arc'}.get(n,n)
halo='stroke="white" stroke-width="4" paint-order="stroke"'
def oval(x,y,rx,ry,c,edge='none',sw=0):
 a.a(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{edge}" stroke-width="{sw}"/>')
def group(x,y=0,scale=1):
 a.a(f'<g transform="translate({x},{y}) scale({scale})">')
def end():a.a("</g>")
def lock(x,y,s=1):
 group(x,y,s)
 a.path('M-7 -1 V-5 A7 7 0 1 1 7 -5 V-1',T,3)
 a.box(-11,-3,22,16,T,'none',0,2.8)
 a.dot(0,3,2.3,W);a.l(0,4,0,8,W,2.6)
 end()
def search(x,y,s=1):
 group(x,y,s)
 a.l(2,3,10,11,V,4)
 a.dot(-3,-3,8,W,V,2.9)
 a.dot(-3,-3,2.5,V)
 end()

a.h1(5,23,'a','Changing the validation policy changes both selections')
a.t(1033,23,'Schematic   ·   Spanish groups   ·   18 methods, 20 shared endpoints',15.8,M,0,'r')
# Both scores are applied under BOTH validation policies. To distinguish the 
# two factors, a common horizontal score key spans the two policy diagrams.
a.l(5,36,1034,36,H,1.15)
a.dot(12,54,5.8,B);a.t(23,60,'ADE',17.8,B,1)
a.t(69,60,'Position error',16.3,I,1)
a.t(6,83,'Mean distance to the',15.55,M)
a.t(6,102,'walker at 0.4 s steps',15.55,M)
# A schematic chart with six corresponding points.
for j in range(6):
 x=189+34*j
 yh=98-5.5*j+6*sin(j*1.3)
 yp=98-10*j
 if j:
  a.l(x,yh,x,yp,tint(B,.35),3.8)
  a.l(x-34,prev,x,yh,I,2.1)
  a.l(x-34,prev2,x,yp,B,2.1)
 prev=yh;prev2=yp
for j in range(6):
 x=189+34*j;a.dot(x,98-5.5*j+6*sin(j*1.3),4.2,I,W,.65,'d')
 if j:a.dot(x,98-10*j,4.15,B,W,.6)
a.l(385,44,385,106,G,1.25)
a.dot(409,54,6.0,O,shape='s');a.t(420,60,'DIME',17.8,O,1)
a.t(475,60,'Velocity error after drift removal',16.3,I,1)
a.t(405,83,'Subtract the mean velocity error over 4.8 s.',15.55,M)
a.t(405,102,'Average the magnitudes at both time scales.',15.55,M)
# Velocity errors at two lags, before and after subtracting the same drift.
# Four equally spaced time marks on the left indicate the two lags.
for j,(span,label,raw) in enumerate([(1,'0.4 s',56),(3,'1.2 s',16)]):
 y=67+29*j
 a.t(729,y+5,label,15.5,I,1)
 for t in range(4):
  if t:a.l(782+(t-1)*17,y,782+t*17,y,H,1.8)
 a.arr(782,y,782+span*17,y,O,3,6)
 for t in range(4):a.dot(782+t*17,y,3.7,O if t in (0,span) else W,O if t in (0,span) else H,1.3)
 a.arr(864,y,864+raw,y,M,2.6,7)
 a.arr(989,y,989+raw-31,y,O,2.8,7)
a.t(892,53,'Raw',15.25,M,1,'m')
a.t(986,53,'Corrected',14.95,O,1,'m')
a.l(864,58,864,104,I,1.25)
a.l(895,58,895,104,O,1.7,'3 3')
a.l(989,58,989,104,I,1.25)
a.arr(929,81,956,81,H,1.75,8)
a.l(5,116,1034,116,G,1.15)
def plaza(x,y,mode):
 # Oblique plaza with a light pavement grid, shaded edges and a recessed crosswalk.
 # Same twenty destination locations on both sides.
 group(x,y)
 def q(r,t):return 47+250*r-46*t,11+24*r+110*t
 def tile(u,v,w,h,fill,edge='none',sw=0):
  a.poly([q(u,v),q(w,v),q(w,h),q(u,h)],edge,sw,'',fill,True)
 for ob,c in [([q(0,1),q(1,1)],'#A5BECA'),([q(1,1),q(1,0)],'#8CAAB9')]:
  a.poly(ob+[(xx,yy+5) for xx,yy in ob[::-1]],c,.9,'',c,True)
 tile(0,0,1,1,'#EDF4F7',H,1)
 for v in range(6):
  for u in range(8):
   tile(u/8,v/6,(u+1)/8,(v+1)/6,['#EFF5F8','#F4F8FA'][(u+v)%2],'#D0DFE7',.72)
 # Narrow dark verge and zebra markings at the entrance.
 tile(.018,0,.187,1,'#D8E5EA')
 for k in range(8):
  tile(.025,.25+.087*k,.181,.300+.087*k,W)
 tile(.187,0,.205,1,'#C4D7DE')
 # Planter and railing at the far edge. No subsequent clipping of the data layer.
 for j in [0,1,2,3]:
  xx,yy=q(.25+.111*j,.026)
  oval(xx,yy,5,1.7,'#A8C1CC')
  a.l(xx,yy,xx,yy-13,M,1.8)
 for ly,co,wt in [(8,H,1.1),(13,M,2.4)]:
  xx,yy=q(.246,.026);x1,y1=q(.587,.026)
  a.l(xx,yy-ly,x1,y1-ly,co,wt)
 for k in [0]:
  # Small wayfinding post with two direction signs
  xx,yy=q(.062,.12)
  oval(xx-3,yy,8,2,'#9DB7C2')
  a.l(xx,yy,xx,yy-30,M,2.7)
  a.poly([(xx-8,yy-31),(xx+10,yy-31),(xx+14,yy-27),(xx+10,yy-23),(xx-8,yy-23)],I,.7,'',I,True)
  a.arr(xx-5,yy-27,xx+9,yy-27,W,1.15,4.6)
  a.poly([(xx+3,yy-21),(xx-10,yy-21),(xx-14,yy-17),(xx-10,yy-13),(xx+3,yy-13)],M,.6,'',M,True)
  a.arr(xx,yy-17,xx-9,yy-17,W,1.15,4.5)
 origin=q(.289,.664)
 def dest(j):
  v,u=divmod(j,4)
  return q(.672+.092*u,.088+.196*v)
 def dr(j,t,bow=0):
  s,z=origin;u,v=dest(j)
  return s+(u-s)*t,z+(v-z)*t+bow*sin(pi*t)
 # Every endpoint remains available to both methods in search mode.
 if not mode:
  for j in range(20):
   a.poly([dr(j,t/40,((j//4)-2)*8)for t in range(41)],'#B8CDDB',1.25)
 # Two distinct illustrative paths to one common endpoint for the fixed policy.
 for j in range(20):
  xx,yy=dest(j)
  if not mode:a.dot(xx,yy,4.5,tint(V,.41),W,1)
  else:a.dot(xx,yy,4.25,W,'#A6BCC9',1.5)
 for score,(jj,bow) in enumerate([[(1,-16),(17,15)],[(10,-27),(10,23)]][mode]):
  col=[B,O][score];sh=['o','s'][score];p=[dr(jj,k/60,bow)for k in range(61)]
  a.poly(p,W,5.4);a.poly(p,col,3.2)
  for k in (2,4,6,8,10):
   u=k/12
   if not mode and score==1:u=.5*u+.5*u**2
   a.dot(*dr(jj,u,bow),3.75,col,W,1,sh)
  if not mode:
   u,v=dest(jj)
   a.dot(u,v,10.4,W,col,1.5)
   a.dot(u,v,6.2,col,'none',0,sh)
 if mode:
  xx,yy=dest(10)
  a.dot(xx,yy,13.8,W,T,2)
  lock(xx,yy-.2,.76)
 # Eight measured positions are shared.
 hh=[(origin[0]-10*j,origin[1]+2.4*j+.11*j*j)for j in range(8)]
 a.poly(hh,I,2.3)
 for u,v in hh:a.dot(u,v,3.55,I,W,.83)
 xx,yy=origin
 oval(xx-3,yy-5,19,3.2,'#B6CDD6')
 person(a,xx,yy-5,72,T,0)
 a.dot(xx,yy,4.85,I,W,1.2)
 end()
def camera(x,y,k):
 c=(B,O)[k]
 group(x,y)
 if k:a.a('<g transform="scale(-1,1)">')
 a.l(0,-15,0,2,I,3)
 a.box(-6,0,12,3.25,I,'none',0,1)
 a.dot(0,-13,4.1,M,I,1)
 a.a('<g transform="rotate(14,0,-19)">')
 a.box(-18,-31,34,16,P,I,1.5,2.1)
 a.box(-18,-31,34,5,tint(c,.57),I,.8,1.1)
 a.box(16,-29,7,13,I,M,.6,1)
 a.l(19,-27,19,-18,c,2)
 for j in range(3):a.l(-13+j*3,-23,-13+j*3,-19,M,1.3)
 a.a('</g>')
 if k:a.a('</g>')
 end()

a.l(519,126,519,311,G,1.3)
for m,x in enumerate([6,535]):
 c=[V,T][m]
 a.box(x-1,119,500,34,tint(c,.925))
 [search,lock][m](x+16,136,.86)
 a.t(x+37,142,['Search','Fixed'][m],18.0,c,1)
 a.t(x+113,142,['Each score selects the best path per method','History selects one endpoint for both scores'][m],15.65,I)
 plaza(x,165,m)
 for j in range(2):
  yy=195+j*77
  col=[B,O][j]
  a.dot(x+315,yy-5,6.15,col,'none',0,['o','s'][j])
  a.t(x+329,yy,['ADE selects','DIME selects'][j],15.85,col,1)
  a.t(x+307,yy+25,name(m,j),18.3,I,1)
 a.l(x+306,245,x+489,245,G)
# Both validation policies use the same fixed endpoint rule at issue time.
for m,x in enumerate([255,775]):
 c=[V,T][m]
 a.l(x,316,x,326,c,2.2)
 a.l(x,326,516,326,c,2.2)
 a.dot(x,316,3.4,c)
a.arr(516,326,516,344,I,2.1,8)
a.box(5,346,1029,81,'#eef4f6')
a.t(17,379,'On test walks',17.8,I,1)
a.t(17,401,'Both policies',15.5,M)
a.l(143,357,143,416,H,1.2)
# Four schematic predictions drawn with two scores and two policies.
for j in range(8):
 x=171+j*13; y=386+6*cos(j*.39)
 if j:a.l(xx,yy,x,y,I,2.4)
 a.dot(x,y,3.8,I,W,.85)
 xx,yy=x,y
for c,sh,dep in [(B,'o',-25),(O,'s',28),(O,'s',-8.8),(B,'o',10.5)]:
 def q(k):return xx+201*k,yy+dep*sin(pi*k)+8*k
 a.poly([q(j/52) for j in range(53)],c,2.75)
 for j in (1,2,3,4,5):a.dot(*q(j/6),4,c,W,1,sh)
lock(xx+208,yy+8,.93)
a.t(507,379,'History fixes the endpoint for all four choices',18.2,I,1)
a.t(507,402,'Each selected method predicts a path to this point.',15.9,M)
a.l(5,438,1034,438,H,1.4)
# Absolute speed errors on the two held-out sets; each row identifies both
# the validation policy and the resulting choice of method.
a.h1(5,464,'b','D24 has the lowest speed error in both tests')
a.t(1033,464,'Mean absolute speed error over 1.2 s (cm/s)   ·   Terrace uses secants',16.0,M,0,'r')
a.t(8,499,'Policy',16.1,M,1)
a.t(116,499,'Score',16.1,M,1)
a.t(210,499,'Selected method',16.1,M,1)
a.l(5,510,1034,510,H,1.2)
a.box(4,511,1030,32,'#EDF4FC')
a.l(5,576,1034,576,G,1.3)
a.l(369,480,369,648,H,1.3)
a.l(706,480,706,648,H,1.3)
for m,co in enumerate([V,T]):
 y=544+66*m
 [search,lock][m](19,y,.85)
 a.t(37,y+5,['Search','Fixed'][m],16.9,co,1)
 for j,c in enumerate([B,O]):
  yy=y+33*(j-.5)
  a.dot(122,yy,6,c,shape=['o','s'][j])
  a.t(136,yy+5.5,['ADE','DIME'][j],16.25,c,1)
  a.t(210,yy+5.5,name(m,j),16.1,I,int(not (m or j)))
for view,X0 in enumerate([388,724]):
 if view:
  group(X0+12,502,.55);camera(0,0,0);end()
 else:a.clock(X0+9,493,.62,T,9)
 values=[[float(val(m,view)[field])for field in ('base','selected')]for m in (0,1)]
 assert min([z for pair in values for z in pair])==values[0][0]
 a.t(X0+32,499,['Spain, groups','Terrace, other camera'][view],16.4,I,1)
 a.t(X0+301,499,['4,320 windows','528 windows'][view],15.75,M,0,'r')
 # The columns use identical scales and row order. Leftmost point is best.
 X=lambda t:X0+7+(t-15)*7.7
 for tick in range(15,46,5):
  x=X(tick)
  a.l(x,511,x,645,H if tick in (15,45) else G,1.05)
  a.t(x,663,tick,15.2,M,0,'m')
 for m in (0,1):
  for j,c in enumerate([B,O]):
   v=values[m][j];x=X(v)
   y=527.5+33*(2*m+j)
   if not(m or j):a.dot(x,y,10.55,W,B,1.73)
   a.dot(x,y,7.1,c,W,1.15,['o','s'][j])
   a.t(X0+301,y+6,fmt(v,2,False),17.5,I if (m or j) else B,1,'r')
a.arr(349,658,172,658,M,1.55,8)
a.t(8,663,'Lower error is better',15.7,M,1)
a.l(5,676,1034,676,H,1.4)
# Intervals cover within-policy contrasts.
a.h1(5,703,'c','The speed gap changes sign')
a.t(1032,703,'Speed error difference (ADE choice − DIME choice, cm/s)',16.3,I,0,'r')
left,mid,right=312,531,750
for xx,t in [(6,'Source'),(111,'Test'),(211,'Policy')]:a.t(xx,736,t,15.8,M,1)
a.t(845,736,'Difference',15.7,I,1,'r')
a.t(1030,736,'Simultaneous 95% CI',15.7,I,1,'r')
a.arr(mid-12,731,left+5,731,B,1.6,8)
a.arr(mid+12,731,right-5,731,O,1.6,8)
for x,txt,c in [(422,'Favours ADE',B),(640,'Favours DIME',O)]:
 a.box(x-60,720,120,20,W)
 a.t(x,736,txt,16.0,c,1,'m')
a.l(5,747,1034,747,H,1.3)
a.box(5,748,1029,24,'#edf3f6')
a.t(6,765,'Group walks',15.55,I,1)
a.t(1028,765,'Within each policy',15.35,I,0,'r')
x=lambda v:mid+v*(right-left)/50
for t in [-20,-10,0,10,20]:
 u=x(t)
 a.l(u,772,u,1004,I if t==0 else G,1.5 if t==0 else 1.0)
 a.t(u,765,fmt(t,0,False),15.65,I,int(t==0),'m')
for j,src in enumerate(['spain','japan']):
 yy=772+j*116
 a.t(6,yy+63,['Spain','Japan'][j],17.0,I,1)
 if j:a.l(5,yy,1034,yy,H,1.25)
 for view in range(2):
  y=yy+29+58*view
  if view==0:
   a.clock(120,y,.63,T,9)
   a.l(103,yy+58,1033,yy+58,G,1.1)
  else:
   group(120,y+8,.50);camera(0,0,0);end()
  a.t(138,y+5.15,['Off-grid','Terrace'][view],15.7,I)
  for m,co in enumerate([V,T]):
   v=y+(m-.5)*26.0
   r=val(m,view,src,'speed')
   gain,lo,hi=(float(r[key])for key in ['gain','simlo','simhi'])
   assert abs(float(r['base'])-float(r['selected'])-gain)<1e-8
   assert left<x(lo)<x(gain)<x(hi)<right
   assert min(x(gain)-x(lo),x(hi)-x(gain))>6.4
   assert not lo<=0<=hi
   [search,lock][m](219,v,.61)
   a.t(234,v+5.3,['Search','Fixed'][m],15.75,co,1)
   a.l(x(lo),v,x(hi),v,co,2.8)
   for point in (lo,hi):a.l(x(point),v-5,x(point),v+5,co,1.8)
   a.dot(x(gain),v,5.7,co,W,1.2,['d','t'][m])
   a.t(839,v+5.55,fmt(gain),16.8,co,1,'r')
   a.t(1028,v+5.5,'['+fmt(lo)+', '+fmt(hi)+']',16.05,I,0,'r')
for xx in [left,right,858]:
 a.l(xx,772,xx,1004,G,1.05)
a.l(5,1004,1034,1004,H,1.25)
a.t(6,1029,'Both policies issue one path from history',15.7,M,1)
a.t(1034,1029,'Terrace uses 1.2 s secants from the other camera for the same nine people.',15.7,M,0,'r')
a.end()
