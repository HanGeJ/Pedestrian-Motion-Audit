"""Figure 1. Exact marginal ambiguity and, separately, the effect of a shared miss."""
from ink import *
from concourse import gradient,oval,walk
a=Paper(1,1138,'What positions reveal about walking speed')
d=data('Fig1_')
halo='stroke="white" stroke-width="4" paint-order="stroke"'
# Position offsets from 1 m/s, in cm. Exchange the two outer atoms at step 6 only.
cols=[T,O,V]
shapes='ost'
weights=[2,1,2]
basepoints=[[-12,-12,-12],[0,-6,0],[6,6,6]]
def offset(k,n,g=0):
 if n==12:return 0.
 if g and n==6:k=2-k
 vals=[0]+basepoints[k]+[0]
 j,f=divmod(n,3)
 return ((3-f)*vals[j]+f*vals[j+1])/3
def segment(k,j,g):return round(1+(offset(k,3*j+3,g)-offset(k,3*j,g))/120,5)
def speedlist(g,j):
 return sorted((segment(k,j,g),k) for k,m in enumerate(weights) for _ in range(m))
def points(n,g):
 return sorted(offset(k,n,g) for k,m in enumerate(weights) for _ in range(m))
for n in range(13):assert points(n,0)==points(n,1)
for g in (0,1):
 assert min(40+offset(k,n+1,g)-offset(k,n,g) for k in range(3) for n in range(12))>=22
 assert [speedlist(g,j)[2][0] for j in range(4)]==([1,.95,1.05,1] if g else [1,1,1,1])
assert [s for s,k in speedlist(0,1)]==[.95,1.,1.,1.,1.]
assert [s for s,k in speedlist(1,1)]==[.85,.85,.95,1.15,1.15]
# For both laws the candidates are the outer trajectories of population I.
# Select the better of these same two whole paths for each realised walk.
def distance(g,k,m):
 return sum(abs(offset(k,n,g)-offset(m,n,0)) for n in range(1,13))/12
def single_error(g):
 return sum(w*distance(g,k,2) for k,w in enumerate(weights))/sum(weights)
assert all(abs(single_error(g)-6.6)<1e-12 for g in (0,1))
def pair_error(g):
 return sum(w*min(distance(g,k,0),distance(g,k,2)) for k,w in enumerate(weights))/sum(weights)
assert all(abs(pair_error(g)-(1.2,2.4)[g])<1e-12 for g in (0,1))
# One reference trajectory. A series of section lines magnifies the possible
# positions; discs are deliberately neutral until paths are assigned in b,c.
a.h1(5,23,'a','Known endpoint   |   Same snapshots, different paths')
a.t(629,22,'Probability',15.6,M,1)
def probmark(x,y,m):
 r=7.1*math.sqrt(m)
 a.dot(x,y,r,I,W,1.4)
for j,m in enumerate([1,2,5]):
 xx=[747,838,917][j]
 probmark(xx,17,m)
 a.t(xx+11+2.2*m,23,str(20*m)+'%',16,I)
def ref(n,z=0,h=0):return (71+n*74.8+z*40,161-1.22*n+z*37-h)
def rect(n0,z0,n1,z1,col):
 a.poly([ref(n0,z0),ref(n1,z0),ref(n1,z1),ref(n0,z1)],'none',0,'',col,True)
def ln(n0,z0,n1,z1,c,w=1,d=''):a.l(*ref(n0,z0),*ref(n1,z1),c,w,d)
def slab():
 edge=gradient(a,'edge',['#87A8BA','#DFE9EC','#5B7B94','#DBE5EE','#86A8BA'],12)
 deck=gradient(a,'deck',['#A3BDCC','#E9F0F3','#FAFCFD','#DBE8EB','#BECDDA'],87)
 for p,q in [((-.4,.77),(12.41,.77)),((-.4,-.77),(-.4,.77)),((12.41,-.77),(12.41,.77))]:
  a.poly([ref(*p),ref(*q),ref(*q,-6),ref(*p,-6)],H,1,'',edge,True)
 rect(-.4,-.77,12.41,.77,deck)
 for t in range(39):
  u=-.38+t/3
  ln(u,-.77,u,.77,'#BCD0D9',.75)
  if t%3==1:a.l(*ref(u,.77),*ref(u,.77,-6),H,.85)
 for r in range(-3,4):ln(-.4,r*.235,12.41,r*.235,'#B7CAD6',.7)
 for z in [-.67,.67]:
  for i in range(52):
   start=-.37+i*.245
   ln(start,z,start+.13,z,'#7F9DAB',2.6)
 for n in range(13):
  if not n%3:
   rect(n-.22,-.77,n+.22,.77,tint(T,.8))
   ln(n,-.77,n,.77,T,1.5)
  else:ln(n,-.22,n,.22,H,1.35)
 ln(0,0,12,0,W,6)
 ln(0,0,12,0,I,2.1)
 for n in range(13):
  x,y=ref(n)
  if not n%3:
   oval(a,x,y,28,8,tint(T,.88),T,1.55,-1.2)
   oval(a,x,y,18,5,W,T,1,-1.2)
  else:
   a.dot(x,y,4.7,I,W,.9)
 for n in range(12):
  x,y=ref(n+.5)
  a.arr(x-7,y,x+6,y,I,1.65,7.5)
a.a('<g transform="translate(0 -9)">')
slab()
# Side elevations represent the constant reference walk only.
def draw_walk(x,y,h,k,uid):
 start=len(a.el)
 walk(a,x,y,h,T,k)
 for i in range(start,len(a.el)):
  for key in ('jacket','pack','arm','trousers'):
   a.el[i]=a.el[i].replace(key+str(k),key+uid)
for j in range(5):
 n=j*3
 x,y=ref(n)
 draw_walk(x,y,103,[0,1,0,2,1][j],'p'+str(j))
 if j==0:
  a.t(x+46,y-75,'Start',17,I,1)
  a.t(x+46,y-52,'0 s',16,M)
 elif j==4:
  a.t(x-43,y-72,'Arrival',17,I,1,'r')
  a.t(x-43,y-49,'4.8 s',16,M,0,'r')
 else:
  a.clock(x-97,y-75,j/4,T,13.8)
  a.t(x-78,y-69,f'{1.2*j:.1f} s',16.4,I,1)
 if j==1:
  a.t(x+35,y-81,'Reference',15.5,M)
  a.t(x+35,y-56,'1 m/s',20,I,1)
 if j==2:
  a.t(x+35,y-81,'Time step',15.5,M)
  a.t(x+35,y-56,'0.4 s',20,I,1)
 if j==3:
  a.t(x+35,y-81,'Distance',15.5,M)
  a.t(x+35,y-56,'4.8 m',20,I,1)
 # Magnified positions on each transverse section.
 if j==0 or j==4:
  a.l(x,y+9,x,207,H,1.6)
  probmark(x,215,5)
  a.t(x,253,'0 m' if not j else '4.80 m',16.5,I,1,'m')
 else:
  a.poly([(x-18,y+8),(x+18,y+8),(x+99,215),(x-99,215)],'none',0,'',gradient(a,'zoom'+str(j),['#BDD4DF','#F1F6F8'],90),True)
  for s in [-1,1]:a.l(x+s*18,y+8,x+s*99,215,H,1.15)
  a.l(x-99,215,x+99,215,H,2)
  for k in range(3):
   z=offset(k,n)
   u=x+9*(z+3)
   probmark(u,215,weights[k])
   a.t(u,248,f'{.4*n+z/100:.2f}',15.6,I,1,'m')
a.t(144,220,'Position (m)',15.8,M,1,'m')
a.l(4,264,1036,264,H,1.25)
a.a('</g>')
a.a('<g transform="translate(0 -13)">')
a.l(520,277,520,724,G,1.3)
# The same markers carry the identity of each path through the exchange.
for g in [0,1]:
 l=g*528
 a.h1(l+5,291,'bc'[g],['Population I   ·   Unchanged order','Population II   ·   Two paths exchange positions'][g])
 a.t(l+5,315,'Offset from steady travel (cm)',15.1,M)
 for ix,k in enumerate([2,1,0]):
  xx=l+279+ix*80
  a.dot(xx,310,6.5,cols[k],W,.85,shapes[k])
  a.t(xx+12,315,f'{weights[k]*20}%',15.6,cols[k],1)
 x=lambda n:l+43+n*36.7
 y=lambda z:378-5.35*z
 # Region used to compute the secant in d and e, with both boundary samples circled.
 a.box(x(3)-12,y(6)-13,x(6)-x(3)+24,y(-12)-y(6)+26,tint(Y,.878))
 for n in [3,6]:a.l(x(n),y(6)-10,x(n),y(-12)+11,tint(Y,.15),1.2)
 a.l(x(3),y(-12)+13,x(6),y(-12)+13,Y,1.8)
 for z in (6,0,-6,-12):
  a.l(x(0),y(z),x(12),y(z),H if z==0 else G,1.2,'4 4' if z==0 else '')
  a.t(x(0)-13,y(z)+5,fmt(z,0),15.4,M,0,'r')
 for n in range(13):
  if n not in (3,6):a.l(x(n),y(6)-8,x(n),y(-12)+10,G,1,'3 4')
  if not n%3:a.t(x(n),475,f'{n*.4:g} s',15.4,I if n in (3,6) else M,int(n in (3,6)),'m')
 for k in [2,0,1]:
  pts=[(x(n),y(offset(k,n,g))) for n in range(13)]
  a.poly(pts,W,6)
  a.poly(pts,cols[k],3.25)
  for i,(xx,yy) in enumerate(pts[1:-1],1):
   if i in (3,6) and k!=1:a.dot(xx,yy,10.2,W,cols[k],1.6)
   a.dot(xx,yy,7.1 if i==6 else 5.9,cols[k],W,1.1,shapes[k])
 for j in [0,12]:a.dot(x(j),y(0),6.6,I,W,1.4)
 # Follow a colour from one boundary of the measured interval to the other.
 a.t(l+5,504,'Position (m)',15.5,M,1)
 for j,k in enumerate((2,1,0)):
  xx=l+112+j*135
  c=cols[k]
  a.dot(xx,498,5.9,c,W,.6,shapes[k])
  for n,loc in ((3,xx+13),(6,xx+78)):
   a.t(loc,504,f'{.4*n+offset(k,n,g)/100:.2f}',16.2,c,1)
  a.arr(xx+50,498,xx+70,498,c,1.65,7.25)
 a.l(l+4,514,l+507,514,G,1.2)
 a.a('<g transform="translate(0 17)">')
 a.h1(l+5,521,'de'[g],'Speed from 1.2 to 2.4 s (m/s)')
 a.t(l+505,521,'One block per 20%',15.3,M,0,'r')
 # In each column five equal probability units fall at the realised secant speeds.
 values=speedlist(g,1)
 med=values[2][0]
 x=lambda z:l+44+(z-.85)*1380
 y=lambda r:607-15*r
 a.box(x(med)-31,530,62,101,tint(Y,.84))
 a.l(x(.85)-22,607,x(1.15)+22,607,H,1.6)
 for val in [.85,.9,.95,1,1.05,1.1,1.15]:
  klist=[k for z,k in values if z==val]
  xx=x(val)
  a.l(xx,607,xx,611,M,1.15)
  a.t(xx,627,f'{val:.2f}',16.1,I if klist else M,int(bool(klist)),'m')
  for j,k in enumerate(klist):
   a.box(xx-19,y(j+1),38,15,cols[k],W,1.25,1)
   a.dot(xx,y(j)-7.5,4.25,W,'none',0,shapes[k])
  if klist:
   a.t(xx,y(len(klist))-5,f'{len(klist)*20}%',15.6,I,1,'m')
 xx=x(med)
 a.arr(xx+103,561,xx+23,598 if g else 561,I,1.45,7)
 a.t(xx+112,566,'Median',16.6,I,1)
 a.box(l+5,636,499,47,P)
 a.t(l+13,656,'Median speed',15.7,I,1)
 a.t(l+13,676,'(m/s)',15.5,M)
 for j in range(4):
  vv=speedlist(g,j)[2][0]
  xx=l+171+j*94
  col=D if vv!=1 else I
  if j==1:a.box(xx-46,636,92,47,tint(Y,.78))
  a.l(xx-46,638,xx-46,681,W,1.6)
  a.t(xx,656,f'{1.2*j:g}–{1.2*(j+1):g} s',14.9,M,0,'m')
  a.t(xx,676,f'{vv:.2f}',19,col,1,'m')
 a.a('</g>')
a.a('</g>')
# One deterministic path, then the same path plus a second alternative.
# Keep both choices fixed across the two laws. Path symbols refer to b.
a.box(4,694,1032,28,tint(I,.937))
a.box(4,722,1032,30,tint(T,.847))
a.box(4,722,5,30,T)
for j,yy in enumerate([708,737]):
 a.t(17,yy+6,['Expected ADE','Expected minADE'][j],16.3,I,1)
 for xx,k in [(203,2),(255,0)][:j+1]:
  a.l(xx-12,yy,xx+12,yy,cols[k],2.3)
  a.dot(xx,yy,6.2,cols[k],W,1,shapes[k])
 if j:a.t(229,yy+5.6,'+',17.5,I,1,'m')
 a.t(281,yy+5.5,['Upper path in b','Both outer paths in b'][j],16.1,I)
 for g,xx in enumerate((528,785)):
  a.t(xx+5,yy+5.5,['Population I','Population II'][g],15.9,M,1)
  a.t(xx+139,yy+6.1,f'{(pair_error(g) if j else single_error(g)):.2f} cm',20 if j else 17.8,'#005E55' if j else I,1)
for xx in [517,774]:a.l(xx,697,xx,749,tint(T,.61),1.3)
# The lower section is a different construction, with one true path and a shared endpoint miss.
a.box(4,761,1032,30,tint(Y,.881))
a.box(4,761,5,30,Y)
a.t(17,782,'Separate example   |   Both forecasts overshoot by 1.20 m',17.4,I,1)
a.t(1028,782,'Three paths on the same line, offset for clarity',15.8,M,1,'r')
a.a('<g transform="translate(0 58)">')
a.h1(5,756,'f','Halfway through the forecast')
a.clock(350,749,.5,T,11.2)
a.t(369,755,'2.4 of 4.8 s',15.4,I,1)
cs=[O,I,B]; symbols=['s','o','d']
def pt(x,r,h=0):return (32+63*x+25*r,884-7*x+60*r-h)
def ln(x,r,u,v,c=G,w=1,d=''):a.l(*pt(x,r),*pt(u,v),c,w,d)
def cover(x,r,u,v,c):
 a.poly([pt(x,r),pt(u,r),pt(u,v),pt(x,v)],'none',0,'',c,True)
def deck():
 g=gradient(a,'plaza',['#D2DFE7','#F6FAFC','#E0EBF0','#F8FBFC','#DCE8ED'],78)
 west=gradient(a,'edge2',['#62829A','#A6B8C5','#90A8B9','#5D7A93'],20)
 for x,r,u,v in [(-.23,2.48,6.27,2.48),(6.27,2.48,6.27,-.44),(-.23,-.44,-.23,2.48)]:
  a.poly([pt(x,r),pt(u,v),pt(u,v,-7),pt(x,r,-7)],H,.9,'',west,True)
 cover(-.23,-.44,6.27,2.48,g)
 for i in range(33):
  x=-.2+i*.2
  ln(x,-.44,x,2.48,'#C3D3DC',.75 if i%5 else 1.3)
  if not i%2:a.l(*pt(x,2.48),*pt(x,2.48,-7),M,.55)
 for j in range(11):ln(-.23,-.41+j*.28,6.27,-.41+j*.28,'#C1D2DB',.86)
 for r in [.5,1.5]:
  ln(-.23,r,6.27,r,W,4);ln(-.23,r,6.27,r,H,1)
 for x,c in [(0,I),(4.8,I),(6,T)]:
  cover(x-.045,-.44,x+.045,2.48,tint(c,.825))
  ln(x,-.44,x,2.48,c,1.65,'6 4' if x else '')
deck()
def pos(k,n):
 return .4*n+(float(d[n][['Delay (m)','','Ramp (m)'][k]]) if k!=1 else 0)
for k,c in enumerate(cs):
 r=k+.16
 for j in range(12):cover(pos(k,j),r-.097,pos(k,j+1),r+.097,tint(c,.68 if j%2 else .85))
 ln(0,r,pos(k,12),r,W,6);ln(0,r,pos(k,12),r,c,2.35)
 for j in range(13):
  x,y=pt(pos(k,j),r)
  if j in [6,12]:oval(a,x,y,8.5,6.65,W,c,1.5,-6)
  a.dot(x,y,5 if j in [0,6,12] else 3.5,c,W,1,symbols[k])
 ln(pos(k,6),k,pos(k,6),r,c,1.7)
def pin(x,c,txt):
 u,v=pt(x,-.42)
 a.a(f'<g transform="translate({u} {v}) scale(.70)">')
 a.path('M0 0 C-5 -11 -15 -17 -15 -28 A15 15 0 1 1 15 -28 C15 -18 5 -12 0 0 Z',W,1.8,'',c)
 a.dot(0,-28,5.8,W);a.a('</g>')
 a.t(u,v-41,txt,15.4,c,1,'m')
 return u,v-19
u,v=pin(4.8,I,'4.80 m');x,y=pin(6,T,'6.00 m')
a.arr(u+14,v-1,x-14,y+2,T,1.85,6);a.arr(x-14,y+2,u+14,v-1,T,1.85,6)
for k in [0,1,2]:
 x,y=pt(pos(k,6),k)
 if k==1:
  draw_walk(x,y,97,1,'actual')
 else:
  a.a(f'<g transform="translate({x} {y}) skewX(-4) scale(.75)">')
  c=cs[k]
  a.path('M-7 -83 Q-11 -96 -3 -101 Q3 -106 9 -99 L11 -93 L15 -89 L12 -87 L11 -81 L6 -81 L6 -77 L11 -74 L13 -58 L26 -48 L29 -44 L25 -42 L7 -52 L6 -47 L16 -30 L24 -7 L32 -3 L33 0 L17 0 L13 -17 L-3 -37 L-11 -19 L-28 -6 L-23 -1 L-26 1 L-39 -5 L-32 -13 L-21 -24 L-11 -49 L-16 -57 L-16 -63 L-24 -44 L-29 -43 L-27 -50 L-17 -75 L-8 -78 Z',c,1.75,'',tint(c,.82))
  a.path('M-9 -77 L-17 -79 Q-22 -79 -23 -73 L-26 -55 L-18 -52 L-12 -68 M-5 -74 Q-9 -69 -4 -64 L7 -52 M0 -48 L-6 -40 M-7 -83 L-6 -77 M-16 -55 L-11 -65',c,1.2)
  a.a('</g>')
for k,(u,v,xx,yy,z)in enumerate([(126,800,153,811,'20 cm behind'),(239,791,221,834,'1.00 m/s'),(314,951,282,938,'60 cm ahead')]):
 c=cs[k]
 align='r' if not k else 's'
 a.l(u+(-8 if k else 8),v-4,xx,yy,c,1.45)
 a.t(u,v,f'{pos(k,6):.2f} m',17,c,1,align,halo)
 a.t(u,v+20,z,15.3,c,0,align,halo)
for k,(x,txt)in enumerate([(14,'Slow start'),(167,'Reference'),(337,'Uniform drift')]):
 a.dot(x,1058,6,cs[k],W,.75,symbols[k]);a.t(x+13,1064,txt,16.6,cs[k],1)
a.l(513,740,513,1072,G,1.3)
for j in [0,1]:
 l=525+j*262
 a.h1(l,756,'gh'[j],['Position error (m)','Speed (m/s)'][j])
 a.t(l+1,780,['Signed, every 0.4 s','At the end of each 0.4 s interval'][j],15.8,M)
 x=lambda n:l+37+15.8*n
 y=lambda v:818+((1.2-v)*87 if not j else (1.8-v)*115)
 a.box(x(6)-6,807,12,157,P)
 for v in [[-.4,0,.4,.8,1.2],[.6,1,1.4,1.8]][j]:
  a.l(x(0),y(v),x(12),y(v),I if v==j else G,1.75 if v==j else 1.1,'5 4' if v==j else '')
  a.t(x(0)-9,y(v)+5,fmt(v,1,False),15.1,M,0,'r')
 for n in [0,6,12]:
  a.l(x(n),808,x(n),964,H if n==6 else G,1.1,'2 4')
  a.t(x(n),984,f'{.4*n:g} s',15.3,M,0,'m')
 vals=[]
 for k in [2,0]:
  arr=[float(r[('Ramp' if k==2 else 'Delay')+[' (m)',' (m/s)'][j]]) for r in d[j:]]
  z=[(x(i+j),y(num))for i,num in enumerate(arr)]
  for u,v in z:a.l(u+1.4*(k-1),y(j),u+1.4*(k-1),v,tint(cs[k],.68),2.4)
  a.poly(z,cs[k],2.45)
  for i,(u,v)in enumerate(z):
   if i+j==6:a.dot(u,v,6.2,W,cs[k],1.55)
   a.dot(u,v,4.3,cs[k],W,.9,symbols[k])
  vals.append(100*sum(abs(num-j)for num in arr)/12)
 if j:
  a.t(x(1),y(1.25)-11,'1.25',15.4,B,1)
  a.t(x(12),y(1.77)-13,'1.77',15.4,O,1,'r')
  a.t(x(12),y(1)+21,'Reference   1.00',15,I,1,'r')
  a.t(x(1)+18,y(.73)+11,'0.73',15.0,O,1,'s')
 else:
  a.t(x(0)+5,839,'Ahead',15.3,M);a.t(x(12),954,'Behind',15.3,M,0,'r')
  a.dot(x(12),y(1.2),5.6,W,T,2.25)
  a.t(x(12),y(1.2)-12,'1.20',15.4,T,1,'r')
 delta=abs(vals[0]-vals[1]);assert round(delta,2)==[27.12,12.20][j]
 c=[O,B][j]
 a.l(l,1000,l+246,1000,tint(c,.4),1.5)
 a.t(l,1030,f'{delta:.2f} '+['cm','cm/s'][j],23,c,1)
 a.t(l,1051,['closer on average','less speed error'][j],16.0,c,1)
 a.t(l,1072,['with a slow start','with uniform drift'][j],16.0,c,1)
a.a('</g>')
a.end()
