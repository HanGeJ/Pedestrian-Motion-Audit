"""Supplementary Figure 3. One measured pair and archived camera contrasts.
All coordinate transformations below are for diagrams and plots only.
"""
from ink import *
from poses import person
a=Paper("S3",1086,'Agreement between views depends on the level of detail')
d=data('FigS3ab')
def col(n):return [(float(r[n+' x (m)']),float(r[n+' y (m)']))for r in d]
raw=col('A');ch=col('Chord A');pr=col('Projected A');rb=col('Raw B');al=col('Aligned B')
q,r=raw[-1];h=math.hypot(q,r)
def rot(p,off,lev,scale=72):
 return [(off+scale*(x*q+y*r)/h,lev-scale*(q*y-r*x)/h)for x,y in p]
def tr(p,c,w=2.5,ds='',mr=4,sh='o'):
 a.poly(p,c,w,ds)
 if mr:
  for x,y in p:a.dot(x,y,mr,c,W,.85,sh)
def ellipse(x,y,rx,ry,c,s='none',sw=1):
 a.a(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" stroke="{s}" stroke-width="{sw}" fill="{c}"/>')
def lens(x,y,co,sg):
 # Camera profiles in the key. The heads are illustrative.
 a.a(f'<g transform="translate({x},{y}) scale({sg},1)" stroke-linejoin="round">')
 a.path('M -12 3 V 16 H -19 V 20 H -6 V 3Z',I,1.3,'',H)
 a.dot(-9,10,5,I);a.dot(-9,10,3,G);a.dot(-9,10,1.1,I)
 a.a('<g transform="rotate(12)">')
 a.poly([(-24,-10),(-16,-16),(10,-16),(16,-11),(16,3),(7,8),(-24,8)],I,1.4,'',G,True)
 a.poly([(-24,-10),(6,-10),(6,8),(-24,8)],I,1.3,'',P,True)
 a.poly([(-25,-11),(-16,-16),(15,-16),(6,-11)],I,1.2,'',W,True)
 a.l(-24,-9,6,-9,co,2.4)
 for i in range(5):a.l(-20+2.4*i,-5,-21+2.4*i,1,I,.95)
 a.box(-6,-3,8,3,co)
 ellipse(10,-1,5.8,10.4,I)
 a.box(10,-11,11,20,M,I,1.1)
 for i in [13,15,17,19]:a.path(f'M{i} -11q-8 10 0 20',G if i!=19 else co,1.4)
 ellipse(21,-1,5.5,10.2,co,I,1.3);ellipse(21,-1,4.1,8.4,I,W,.9)
 ellipse(21.9,-1,2.1,4.8,'#3A7189');ellipse(21,-4,1.1,1.9,W)
 a.a('</g></g>')

a.h1(5,23,'a','Two measurements of the same walk')
a.t(586,23,'EPFL Terrace   /   4.8 s',15.2,M,0,'r')
a.h1(619,23,'b','Departures from a straight path')
a.l(602,5,602,332,G)
for x,c,s,lab in [(34,B,'o','Camera A'),(228,O,'s','Camera B')]:
 lens(x,61,c,1 if c==B else -1)
 a.l(x+40,61,x+72,61,c,2.7);a.dot(x+56,61,5.5,c,W,.8,s)
 a.t(x+80,66,lab,16,c,1)
a.l(403,61,435,61,T,2.9,'6 4');a.t(443,66,'A, six coordinates',15,T,1)
a.t(624,66,'Deviation in ground y (cm)',15.6,M,1)
for j,label in enumerate(['Original measurements','Align both ends']):
 off=34+313*j;lev=249
 a.t(off+112,110,label,17.2,I,1,'m')
 pa=rot(raw,off,lev,58);pb=rot([rb,al][j],off,lev,58)
 # Orthogonal map, common metre spacing.
 x1=off-21;x2=off+245;y1=131;y2=284
 a.box(x1,y1,x2-x1,y2-y1,'#F4F8FA')
 for i in range(5):a.l(off+i*58,y1,off+i*58,y2,'#D7E3EB',1.0)
 for i in range(3):a.l(x1,lev-i*58,x2,lev-i*58,'#D7E3EB',1.0)
 if j:
  for i in [0,12]:
   x,y=pa[i];u,v=rot(rb,off,lev,58)[i]
   a.dot(u,v,4.5,W,O,1.55,'s')
  a.poly([rot(rb,off,lev,58)[i] for i in (0,12)],tint(O,.39),1.5,'6 4')
  a.arr(off+85,lev+16,off+85,lev+1,O,1.85,6)
  a.arr(off+155,lev+19,off+155,lev+1,O,1.85,6)
 else:
  for p,c in [(pa,B),(pb,O)]:a.l(*p[0],*p[-1],tint(c,.08),1.75,'5 5')
 if j:a.l(*pa[0],*pa[-1],I,1.7,'5 5')
 for k in range(12):
  a.poly([pa[k],pa[k+1],pb[k+1],pb[k]],'none',0,'',tint(V,.82),True)
  a.l(*pa[k],*pb[k],H,1.15)
 tr(pa,B,3,'',4.7);tr(pb,O,2.75,'',4.5,'s')
 # The same step is highlighted in the two maps and the residual profile.
 for p,c,sh in [(pa,B,'o'),(pb,O,'s')]:
  a.dot(*p[6],6,c,W,1.5,sh)
 a.t(off+98,147,'Step 6',14.9,I,1,'m')
 xx=min(p[6][1]for p in [pa,pb])
 a.l(off+98,151,off+98,xx-9,M,1.3)
 if j:
  for i in (0,-1):
   a.dot(*pa[i],5,I,W,1.25);focus(a,*pa[i],9,T)
  a.t(off,308,'Same start',15.4,T,1,'s')
  a.t(off+230,308,'Same end',15.4,T,1,'r')
 else:
  a.t(off-8,308,'Start',15.4,I,1)
  a.t(off+234,308,'End',15.4,I,1,'r')
  a.ticks(off+71,303,off+129,303,I);a.t(off+136,308,'1 m',15.2,I)
a.arr(285,207,318,207,I,2.65,10)
X=lambda t:669+t*29.1
Y=lambda t:272-1.72*t
a.box(X(6)-11,Y(100),22,172,tint(V,.91))
for k in (0,25,50,75,100):
 a.l(X(0),Y(k),X(12),Y(k),G if k else I,1.4)
 a.t(X(0)-12,Y(k)+5,str(k),15.2,M,0,'r')
for k in (0,3,6,9,12):a.t(X(k),298,k,15.3,I if k==6 else M,k==6,'m')
a.t(847,324,'Future step',15.3,M,1,'m')
for lab,c,sh in [('A',B,'o'),('B',O,'s'),('Projected A',T,'d')]:
 pts=[(X(i),Y(float(row[lab+' residual y (cm)'])))for i,row in enumerate(d)]
 tr(pts,c,2.75,'6 4'if c==T else '',0 if c==T else 5.35,sh)
 if c==T:a.dot(*pts[6],4.9,T,W,.85,'d')
a.l(5,343,1034,343,H)

a.h1(5,376,'c','Agreement falls for finer detail')
a.h1(484,376,'d','Rebuilding the walk from slow to fast changes')
a.l(465,356,465,765,G)
a.t(8,414,'Mode',15.2,M,1)
a.t(112,414,'Shape',15.2,M,1,'m')
a.t(319,414,'Agreement and 95% interval',15.2,M,1,'m')
X=lambda z:245+201*z
a.box(X(.5),432,X(1)-X(.5),250,tint(T,.945))
for v in [-.2,0,.5,1]:
 x=X(v)
 a.l(x,432,x,682,T if v==.5 else H if not v else G,1.8 if v==.5 else 1.45,'5 4'if v==.5 else '')
 a.t(x,701,fmt(v,1,False)if v not in (0,1) else str(v),15.4,T if v==.5 else M,v==.5,'m')
for j,row in enumerate(data('FigS3c')[:5]):
 y=457+50*j;n=[1,2,3,4,6][j]
 a.t(8,y+5,['1','2','3','4–5','6–11'][j],16.4,I,1)
 a.l(61,y,168,y,G)
 if j<4:a.l(7,y+25,453,y+25,tint(G,.35),1.0)
 for k in range(n,[2,3,4,6,12][j]):
  color=[V,T,B,M,H][j]
  ps=[(58+111*i/92,y-13*sin(k*pi*i/92))for i in range(93)]
  if j<3:a.poly(ps,'none',0,'',tint(color,.80),True)
  a.poly(ps,tint(color,.37 if j==4 and k<11 else .0 if j<3 else .13),2.8 if j<4 else 1.35)
 v=float(row['S']);c=T if j<2 else I
 a.ci(X(float(row['lo'])),X(v),X(float(row['hi'])),y,c,'o',5.4)
 a.t(X(float(row['lo']))-(8 if j==3 else 11) if j in (0,1,3) else X(float(row['hi']))+11,y+5,fmt(v,2,False),15.9,c,1,'r' if j in (0,1,3) else's')
a.l(6,730,32,730,T,2,'4 4')
a.t(42,735,'Above 0.5, copying a mode at full strength',15.5,I,1)
a.t(42,757,'reduces squared error against the other camera.',15.1,M)

# Exploded view. Each level is rotated and shifted as one plane.
# Mode 1 of the supplied two-mode projection is its midpoint residual
# multiplied by the first sine profile, because mode 2 vanishes there.
one=[tuple(x+(z-y)*sin(k*pi/12) for x,y,z in zip(p,ch[6],pr[6]))for k,p in enumerate(ch)]
# Cross-check against both retained sine coefficients from recorded A.
for axis in range(2):
 f1,f2=[sum((p[axis]-u[axis])*sin(t*m*pi/12)for t,(p,u)in enumerate(zip(raw,ch)))/6 for m in (1,2)]
 for t,p in enumerate(pr):
  assert abs(p[axis]-ch[t][axis]-f1*sin(t*pi/12)-f2*sin(2*t*pi/12))<1e-7
layers=[raw,pr,one,ch]
colors=[B,T,V,I]
fn=lambda arr,j:rot(arr,590-j*24,488+j*82+(6*j if j<3 else 0),52.0)
# Trajectory slices linked at start, midpoint and end.
for k in [0,6,12]:
 a.poly([fn(layers[j],j)[k]for j in range(4)],H,1.5,'4 4')
for j in reversed(range(4)):
 x=590-j*24;y=488+j*82+(6*j if j<3 else 0);co=colors[j]
 shape=fn(layers[j],j); chord=fn(ch,j)
 # Fine endcaps give each layer a shared anchor.
 if j!=3:
  a.poly(shape+chord[::-1],'none',0,'',tint(co,.915),True)
  a.poly(chord,H,1.55,'5 4')
  for k in [2,4,6,8,10]:a.l(*shape[k],*chord[k],tint(co,.6),1.25)
  if j<=1:a.poly(fn(layers[j+1],j),colors[j+1],2.25,'5 4')
 tr(shape,co,2.6,'',4.1,'d' if j==1 else 'o')
 for k in (0,-1):a.dot(*shape[k],5,I,W,1.25)
 a.dot(*shape[6],5.2,co,W,1.3,'d' if j==1 else 'o')
 a.l(shape[-1][0]+9,y,816,y,G,1.15)
 a.t(827,y-40,[ 'Recording A','Two slow modes','First slow mode','Straight path'][j],17.2,co,1)
 a.t(827,y-18,['All 24 coordinates','Keep 6 coordinates','Keep 4 coordinates','2 endpoint coordinates'][j],15.15,M)
 if j in (1,2):
  pts=[(828+83*i/48,y-9*sin((3-j)*pi*i/48))for i in range(49)]
  a.l(828,y,911,y,G);a.poly(pts,co,2.6)
  a.t(922,y+5,'on both axes',15.0,co)
 if j==3:
  a.arr(828,y,898,y,I,2.4,8)
  a.dot(828,y,3.8,I);a.t(910,y+5,'Start to end',15,M)
 if not j:
  a.l(828,y,869,y,T,2.3,'5 4');a.t(881,y+5,'6-coordinate path',15,T)
a.arr(491,687,550,463,M,1.9,9)
a.t(493,439,'More detail',15.3,I,1)
a.t(492,757,'Same start, same end',15.3,M,1)
a.l(6,778,1034,778,H)

a.h1(5,814,'e','Six coordinates improve reconstruction across views')
a.t(1034,814,'660 pairs   /   528 windows   /   9 people',15.2,M,0,'r')
a.t(5,846,'Input from camera A',15.6,M,1)
a.t(226,846,'View B',15.4,M,1)
a.t(407,846,'ADE (cm)',15.4,M,1,'m')
a.t(664,846,'Change in ADE (cm)',15.4,M,1,'m')
a.t(1032,846,'Mean and 95% interval',15.4,M,1,'r')
for j,(x,title) in enumerate([(353,'Full'),(449,'Six')]):a.t(x,869,title,15.0,M,1,'m')
a.arr(382,864,418,864,M,1.6,7)
X=lambda v:791+151*v
for v in [-1.8,-1.2,-.6,0]:
 a.l(X(v),872,X(v),1041,I if not v else G,1.45)
 a.t(X(v),1068,fmt(v,1,0),15.2,M,0,'m')
a.l(505,864,787,864,G,1.35);a.arr(700,864,543,864,T,1.85,9)
for j,row in enumerate(data('FigS3e')[:4]):
 y=893+j*39+11*(j//2);e=float(row['est']);lo=float(row['simlo']);hi=float(row['simhi'])
 c=T if j<2 else B
 if j==2:a.l(7,951,1033,951,G)
 if j%2==0:
  a.t(7,y-14,['Copy the recording','Forecast the interior'][j//2],16.8,c,1)
  # Input schematic: both cases use known endpoints. Only one sees the interior.
  def anchored(t):return (65+132*t,y+33-26*sin(t*pi))
  person(a,42,y+36,38,T if j==0 else B,2)
  if not j:
   tr([anchored(t/12)for t in range(13)],c,1.9,'',3.65)
  else:
   a.l(67,y+33,195,y+33,G,1.5,'4 5')
   a.t(132,y+29,'Hidden',15,M,1,'m')
   tr([(5+5*i,y+38-0.56*i)for i in range(8)],B,1.85,'',2.25)
  for k in [0,1]:
   x,z=anchored(k);a.dot(x,z,5,I,W,.85)
  focus(a,x,z,8.8,c)
 a.t(226,y+5,'Aligned' if j%2==0 else 'Original',15.3,I)
 for x,v in [(353,float(row['right'])),(449,float(row['left']))]:a.t(x,y+5,fmt(v,2,False),15.5,I,0,'m')
 a.arr(385,y,417,y,tint(M,.30),1.55,7)
 a.ci(X(lo),X(e),X(hi),y,c,'o' if j<2 else 'd')
 v=fmt(e,3)if j!=3 else '≈ 0'
 a.t(1032,y+5,f'{v}   [{fmt(lo,3,False)}, {fmt(hi,3,False)}]',15.35,I,0,'r')
a.t(6,1069,'Negative change favours six coordinates',15.3,T,1)
a.end()
