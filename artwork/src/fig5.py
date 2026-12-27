"""Recorded-endpoint control. Python 3.10+, Inkscape and Liberation Sans.
The plan views in a and b read the archived coordinates. The seven-path geometry
and two mixing examples in c and d are diagrams. Numerical panels read
the archived summary tables. The script does not fit or rescore any model.
"""
from ink import *
from concourse import walk,gradient,oval
from collections import defaultdict

a=Paper(5,997,'Knowing the endpoint leaves a gap between fitting and prediction')
a.a('<desc>Two paths to measured endpoints. Mixing seven rules limits the region that can be reached. A three-curve illustration separates choosing weights in hindsight and predicting them from history. With thirteen rules we show the gap from hindsight separately from the comparison of two forecasts.</desc>')

def rows(file):
 with (base/'data'/file).open(encoding='utf-8-sig',newline='') as fh:
  return list(csv.DictReader(fh))

def group(name):a.a('<g id="'+name+'">')
def close():a.a('</g>')
def target(x,y,r=7):
 a.dot(x,y,r,W,I,2.2)
 a.dot(x,y,r*.43,I)
def flag(x,y):
 a.l(x,y-25,x,y-7,I,1.9)
 a.path(f'M{x} {y-34} q8 -6 18 0 l0 13 q-10 -5 -18 0 Z',I,1,'',I)
 target(x,y,7.7)
def eye(x,y,open_=True):
 c=T if open_ else I
 a.path(f'M{x-13} {y} Q{x} {y-15} {x+13} {y} Q{x} {y+15} {x-13} {y} Z',c,1.8,'',W)
 a.dot(x,y,4.8,c)
 a.dot(x+1,y-1.4,1.4,W)
 if not open_:
  a.l(x-9,y-10,x+9,y+10,W,5.5)
  a.l(x-9,y-10,x+9,y+10,c,2.4)


rec,cho,acc,dec,hist='recorded','chord','minimum_acceleration','D24','history'
col={rec:I,cho:V,acc:O,dec:B,hist:T}
shape={rec:'o',cho:'t',acc:'s',dec:'d',hist:'o'}
def marker(k,x,y,r=4,sw=1.05):
 a.dot(x,y,r,col[k],W,sw,shape[k])
def dash(k):return '6 4' if k==cho else ''
walks=defaultdict(lambda:defaultdict(dict))
for row in rows('Fig5_S5ab_Two_walks.csv'):
 walks[row['window']][row['path']][int(row['step'])]=float(row['x_m']),float(row['y_m'])
stats=rows('Fig5_S4cd_Thirteen_rules.csv')
assert [r['domain'] for r in stats]==['station','solo','spain','japan']
for row in stats:
 assert row['unit']=='cm'
 assert math.isclose(float(row['Step13'])-float(row['D24']),float(row['Step13_minus_D24']),abs_tol=1e-8)
 assert float(row['simlo'])<=float(row['Step13_minus_D24'])<=float(row['simhi'])

# Keep the physical aspect ratio in each local coordinate system.
# The measured displacement to the endpoint defines the horizontal axis.
def plan(right):
 key='Spain1377' if right else 'ETH1064'
 group('plan-'+key)
 d=walks[key]
 off=530 if right else 0
 origin=d[rec][0]
 displ=[v-u for v,u in zip(d[rec][12],origin)]
 norm=math.hypot(*displ)
 ex,ey=[z/norm for z in displ]
 w=370. if right else 436.
 scale=w/norm
 x0=off+(70 if right else 38)
 y0=72 if right else 163
 def xy(k,j):
  u,v=[x-y for x,y in zip(d[k][j],origin)]
  return x0+scale*(u*ex+v*ey), y0-scale*(ex*v-ey*u)
 a.h1(off+5,23,'b' if right else 'a','Spain, a turn on a solo walk' if right else 'ETH, near-straight walk')
 a.t(off+497,23,f'Start to end    {norm:.2f} m',15.3,I,1,'r')
 # The grid is a square lattice with spacing 1 m.
 for k in range(0,int(norm)+1):
  x=x0+k*scale
  a.l(x,y0-11 if right else y0-92,x,y0+134 if right else y0+11,tint(H,.70),1,'3 4')
 for k in range(1,2 if right else 3):
  y=y0+scale*k*(1 if right else -1)
  if y<76:continue
  a.l(x0,y,x0+w,y,tint(H,.72),1,'3 4')
 a.poly([xy(rec,t) for t in range(13)]+[xy(cho,t)for t in range(11,0,-1)],'none',0,'',gradient(a,'space'+key,['#F2EDF9','#EEEAF5','#FAF9FC'],90),True)
 for k in [cho,dec,acc]:
  for j in range(1,12):
   if k==dec or k==cho:a.l(*xy(rec,j),*xy(k,j),tint(col[k],.68),1.02)
 for k in [cho,acc,dec,rec]:
  curve=[xy(k,j)for j in range(13)]
  a.poly(curve,col[k],2.8 if k==rec else 2.1,dash(k))
  for p in curve[1:-1]:marker(k,*p,4.15,1.)
  for j in (0,12):assert math.dist(xy(k,j),xy(rec,j))<1.e-5
 for k in [cho,dec,acc]:
  a.l(*xy(rec,5),*xy(k,5),col[k],2.6)
  assert math.isclose(math.dist(xy(rec,5),xy(k,5))/scale,math.dist(d[rec][5],d[k][5]),abs_tol=1.e-9)
 for k in [cho,acc,dec,rec]:marker(k,*xy(k,5),6.75,1.05)
 flag(*xy(cho,12))
 walk(a,x0-(31 if right else 7),y0-(1 if right else 9),39 if right else 57,I,1 if right else 2)
 a.dot(x0,y0,6.1,I,W,1.35)
 if right:
  a.t(x0-17,y0+25,'Start',14.9,I,1,'r')
  a.t(x0+w+12,y0+25,'Goal',15.4,I,1)
  px,py=xy(cho,5)
  a.clock(px-89,49,5/12,T,9);a.t(px-20,54,'Step 5',15.6,I,1,'r')
  a.poly([(px-15,49),(px,49),(px,py-11)],I,1.3)
 else:
  a.t(x0,y0+25,'Start',14.9,I,1,'m');a.t(x0+w,y0+25,'Goal',15.4,I,1,'m')
  px,py=xy(dec,5)
  a.clock(px-91,55,5/12,T,9);a.t(px-22,60,'Step 5',15.6,I,1,'r')
  a.poly([(px-16,55),(px,55),(px,py-11)],I,1.3)
 a.t(off+9,232,'Error at step 5 (cm)',15.3,I,1)
 # The colour behind the best distance is keyed to exactly one time point.
 best=min([cho,acc,dec],key=lambda k:math.dist(d[rec][5],d[k][5]))
 for j,k in enumerate([cho,acc,dec]):
  x=off+178+82*j
  if k==best:
   a.box(x-11,214,76,25,tint(col[k],.91))
   a.l(x-11,239,x+65,239,col[k],1.95)
  marker(k,x,227,5.4)
  a.t(x+11,232,f'{100*math.dist(d[rec][5],d[k][5]):.2f}',15.9,col[k],1)
 x,y=off+423,230
 a.ticks(x,y,x+scale,y,I);a.t(x+scale/2,y-8,'1 m',15.2,I,1,'m')
 close()
plan(False);plan(True)
a.l(519,4,519,237,G)
a.l(5,247,1034,247,G,1.1)
for x,k,tag in [(23,rec,'Recorded walk'),(227,cho,'Straight line'),(409,acc,'Min. acceleration'),(627,dec,'D24 forecast')]:
 a.l(x,267,x+35,267,col[k],2.6,dash(k));marker(k,x+17.5,267,5.5)
 a.t(x+45,272,tag,15.7,col[k],1)
target(820,267,6.5);a.t(838,272,'Known endpoint',15.7,I,1)
a.l(5,289,1034,289,H)

# Cross-section of the attainable region at an interior step.
# The three velocity departures are schematic. Within each ray lengths
# follow the respective scalar recurrences, using persistence 0.76 for C.
def memory(rho):
 b=[sum(rho**n for n in range(13-i)) for i in range(1,13)]
 k=-sum(rho**n for n in range(1,13))/sum(x*x for x in b)
 v=1;path=[0]
 for bi in b:
  v=rho*v+k*bi
  path.append(path[-1]+v)
 assert abs(path[-1])<1.e-10
 return path
def jerk_trace():
 b=[(13-i)*(14-i)/2 for i in range(1,13)]
 k=-12/sum(v*v for v in b)
 d=0;v=1;path=[0]
 for bi in b:
  d+=k*bi;v+=d;path.append(path[-1]+v)
 assert abs(path[-1])<1.e-10
 return path
def panel_hull():
 a.a('<g id="seven-rule-cross-section" transform="translate(0,-48)">')
 a.h1(4,367,'c','Mixtures stay inside the triangle')
 a.t(460,367,'Illustration',15.55,M,1,'r')
 a.t(8,393,'The seven markers show possible positions at step 6.',15.3,M)
 # The rail moves diagonally in the picture to separate time slices.
 ra,rb,rc=memory(1.),memory(.76),memory(.38)
 rj=jerk_trace()
 traces=[[0]*13,ra,rj,ra,rb,rc,rb]
 vertices=[(0,0)]+[(-69/rj[6],-79/rj[6])]*2+[(102/ra[6],-41/ra[6])]*3+[(8/rb[6],79/rb[6])]
 def xy(j,t):
  u,v=vertices[j]
  return 27+417*t/12+u*traces[j][t],555-39*t/12+v*traces[j][t]
 hull=[2,3,6]
 face=gradient(a,'envelope',['#fffdfb','#fff0e8','#fffdfb'],0)
 a.poly([xy(j,t)for j,ts in [(2,range(7)),(3,range(6,13)),(6,range(11,0,-1))]for t in ts],'none',0,'',face,True)
 for j in [2,1,6,3,4,5]:
  a.poly([xy(j,t) for t in range(13)],tint(O,.31 if j in hull else .52),1.9 if j in hull else 1.4)
 for t in [2,4,8,10]:
  a.poly([xy(j,t) for j in hull],tint(O,.49),1.1,'3 5','none',True)
 a.poly([xy(j,6) for j in hull],O,2.1,'',gradient(a,'slice',['#FDEAE2','#FBDACB','#FAD1BC'],68),True)
 a.l(*xy(0,0),*xy(0,12),V,2.05,'6 5')
 marks='tssdddo'
 for j in hull:a.l(*xy(0,6),*xy(j,6),D,1.85)
 for j in range(7):
  a.dot(*xy(j,6),6.1,O if j else V,W,1.55,marks[j])
 # Euclidean projection on upper edge. Mark the right angle exactly.
 A,C=xy(2,6),xy(3,6)
 dx,dy=(C[0]-A[0])/math.dist(A,C),(C[1]-A[1])/math.dist(A,C)
 x,y=A[0]+.59*(C[0]-A[0]),A[1]+.59*(C[1]-A[1])
 def plane(u,v):return x+dx*u+dy*v,y+dy*u-dx*v
 a.poly([plane(0,12),plane(12,12),plane(12,0)],T,1.48)
 a.l(x,y,*plane(0,53),T,3.4)
 a.dot(x,y,6.25,W,T,2.7);a.dot(*plane(0,53),7.2,I,W,1,'o')
 a.t(305,427,'Reference position',15.2,I,1)
 a.l(*plane(10,55),299,422,I,1.25)
 a.t(328,464,'Closest point',15.2,T,1)
 a.poly([(x+11,y-5),(303,459),(319,459)],T,1.3)
 x,y=xy(0,0)
 a.dot(x,y,6.2,I,W,1.5);walk(a,x-5,y-15,46,I,2)
 a.t(x,y+25,'Start',15.3,I,1,'m')
 x,y=xy(0,12);target(x,y,7.7)
 a.t(x,y-19,'End',15.3,I,1,'m')
 a.t(201,568,'Straight line',15.3,V,1,'r','paint-order="stroke" stroke="#fff7f2" stroke-width="3"')
 a.l(207,563,226,542,V,1.4)
 a.t(293,617,'Reachable region',15.7,D,1)
 a.poly([(285,610),(274,601),(269,565)],D,1.35)
 a.l(5,642,460,642,G)
 a.l(9,665,35,665,T,3.2);a.dot(9,665,4,W,T,1.7)
 a.t(45,670,'Smallest error at this step',15.35,T,1)
 a.t(8,698,'Here the mixtures fill the triangle.',15.3,I)
 a.t(8,718,'Finding the nearest point requires the future.',15.3,I)
 close()
panel_hull()
a.l(481,306,481,671,G)
# A controlled schematic of two decisions on the same illustrative paths.
# For the hindsight decision project the target on the vertical section.
# The learned weights here are schematic and independent of the target.
cols=['#7553AC','#4D8EBC','#D69B23']
def candidates(t):
 amp=sin(pi*t)
 baseline=455-10*t
 return [baseline+z*amp for z in [-55,-4,51]]
def test_walk(t):
 return candidates(t)[1]+sin(2*pi*t)*(27+8*sin(pi*t))
def weights(t,known):
 if t<=0 or t>=1:return [0,1,0]
 if known:
  ys=candidates(t)
  e=test_walk(t)-ys[1]
  l=max(0,min(1,-e/(ys[1]-ys[0])))
  r=max(0,min(1,e/(ys[2]-ys[1])))
  return [l,1-l-r,r]
 z=[math.exp(p) for p in (-1.35+3.55*t,.66,1.62-3.9*t)]
 return [v/sum(z)for v in z]
def pos(t,known):
 return sum(u*v for u,v in zip(candidates(t),weights(t,known)))
def choose(known):
 group('using-the-walk' if known else 'using-the-history')
 x0=530 if known else 800
 x=lambda t:x0+219*t
 ts=[i/12 for i in range(13)]
 c=T if known else O
 colour=T if known else I
 title='Fit in hindsight' if known else 'Predict in advance'
 eye(x0+13,380,known)
 a.t(x0+36,385,title,16.9,c,1)
 if not known:a.box(x0+3,398,213,109,'#F5F8FA')
 j=4
 a.box(x(j/12)-8,394,16,190,tint(c,.88))
 for t in ts[1:-1]:
  u,_,v=candidates(t)
  a.l(x(t),u,x(t),v,tint(H,.48),1)
 for i,color in enumerate(cols):
  pts=[(x(t),candidates(t)[i]) for t in ts]
  a.poly(pts,color,2.05)
  for p in pts[1:-1]:a.dot(*p,3.2,color,W,.65)
 for i in (1,2):
  a.l(x0-12*(i-1),455-8*(i-1),x0-12*i,455-8*i,I,2.3)
  a.dot(x0-12*i,455-8*i,3.5,I,W,.85)
 pts=[(x(t),pos(t,known))for t in ts]
 if known:
  test=[(x(t),test_walk(t)) for t in ts]
  a.poly(test,I,5.85,'7 4')
  for t in ts[1:-1]:
   u,_,v=candidates(t);assert math.isclose(pos(t,True),max(u,min(v,test_walk(t))),abs_tol=1e-8)
 a.poly(pts,c,2.65)
 for t,(xx,yy) in zip(ts[1:-1],pts[1:-1]):
  a.dot(xx,yy,6 if t==j/12 else 4,c,W,1.2,'o' if known else 's')
 a.dot(x0,455,5,I,W,1.05);target(x(1),445,6)
 a.t(x0+109,529,'Weight of each rule by step',15.1,M,0,'m')
 for i,t in enumerate(ts[1:-1],1):
  yy=539
  for u,co in zip(weights(t,known),cols):
   if u>1.e-9:a.box(x(t)-7.45,yy,14.9,42*u,co)
   yy+=42*u
  if i in (1,j,7,11):a.t(x(t),602,str(i),14.95,c if i==j else M,int(i==j),'m')
 a.dot(x0+5,627,6.4,c,W,.8,'o' if known else 's')
 a.t(x0+20,632,'Best fit at each step'if known else 'Predicted mixture',16.1,c,1)
 a.t(x0-5,658,'All positions visible'if known else 'History and endpoint only',15.6,I)
 close()
a.h1(496,319,'d','Hindsight changes the weights')
a.t(498,345,'Three example rules',15.7,M,1)
for i,c in enumerate(cols):
 x=670+39*i
 a.l(x,340,x+25,340,c,2.6);a.dot(x+12,340,4.2,c,W,.9)
a.l(815,340,850,340,I,2.5,'6 4')
a.t(857,345,'Illustrative reference',15.6,I,1)
a.l(767,364,767,667,G)
choose(True);choose(False)
# The two quantitative panels use all 13 archived rules. The common
# baseline across both panels is the forecast mixture, Step13.
a.l(5,689,1034,689,H,1.45)
a.a('<g transform="translate(0,-46)">')
# Mean ADEs and hindsight differences are descriptive. The stored intervals
# quantify the separate Step13 minus D24 comparison only.
a.h1(5,763,'e','Step13 falls short of the hindsight fit')
a.h1(677,763,'f','D24 leads in three settings')
a.l(662,747,662,1038,H)
eye(19,790,True);a.dot(49,790,6,T,W,.9);a.t(62,795,'H13   Hindsight',15.6,T,1)
eye(230,790,False);a.dot(259,790,6,O,W,.9,'s');a.t(272,795,'Step13   Forecast',15.6,O,1)
a.t(644,795,'13 rules',15.6,I,1,'r')
a.t(680,795,'Step13 minus D24 (cm)',15.5,I,1)
a.t(1031,795,'Known endpoint',15.25,M,0,'r')
def xx(v):return 148+8.1*v
def xf(v):return 711+20*v
for i in [0,10,20,30,40]:
 x1=xx(i)
 a.l(x1,837,x1,997,H if not i else tint(G,.53),1.06)
 a.t(x1,829,str(i),14.9,M,0,'m')
a.t(4,829,'ADE (cm)',15.4,M,1)
a.t(604,829,'Gap (cm)',15.3,I,1,'m')
a.l(553,816,553,998,G,1)
for i in [0,2,4,6]:
 a.l(xf(i),837,xf(i),998,H if i==0 else G,1.5 if not i else 1)
 a.t(xf(i),829,str(i),14.9,M,0,'m')
a.t(1031,829,'Difference [95% CI]',15,M,1,'r')
a.l(4,837,649,837,H,1.1);a.l(678,837,1033,837,H,1.1)
for j,z in enumerate(stats):
 y=858+40*j
 a.t(4,y+5,['Eindhoven','Spain, solo','Spain, groups','Japan, groups'][j],16.0,I,1)
 if j:
  a.l(4,y-20,647,y-20,G,.85)
  a.l(678,y-20,1031,y-20,G,.85)
 h,s=[float(z[k])for k in ['H13','Step13']]
 gap=s-h
 assert round(gap,2)==[10.79,27.61,27.16,25.54][j]
 x1,x2=map(xx,[h,s])
 a.l(x1,y,x2,y,tint(I,.63),3.5)
 a.dot(x1,y,6.45,T,W,1.1)
 a.dot(x2,y,6.45,O,W,1.1,'s')
 a.t(x1-11,y+5,f'{h:.2f}',15.5,T,1,'r')
 a.t(x2+12,y+5,f'{s:.2f}',15.5,O,1)
 a.t(604,y+6,f'{gap:.2f}',19,I,1,'m')
 dif,l,u=[float(z[k])for k in ['Step13_minus_D24','simlo','simhi']]
 if l<=0<=u:
  # Show the full, very short interval on the common scale and enlarge only
  # this interval about zero in the inset. No opaque marker on the main scale.
  assert j == 0 and -0.10<l<0<u<0.10
  a.l(xf(l),y,xf(u),y,M,1.75)
  for xv in [l,u]:a.l(xf(xv),y-6,xf(xv),y+6,M,1.15)
  a.l(xf(dif),y-3.8,xf(dif),y+3.8,I,1.15)
  for side in [-1,1]:a.l(xf(dif)+6,y+side*4,733,y+side*14,H,1.0)
  a.box(733,y-17,140,34,'#f0f6f8',H,.9,2)
  a.t(742,y+5,'×20',15.2,M,1)
  zx=lambda v:819+20*20*v
  cy=y-6
  a.l(zx(0),y-14,zx(0),y+2,M,1.35)
  a.t(zx(0),y+14,'0',14.8,M,1,'m')
  a.l(zx(l),cy,zx(u),cy,M,2.5)
  for xv in [l,u]:a.l(zx(xv),cy-6,zx(xv),cy+6,M,1.95)
  a.dot(zx(dif),cy,3.55,W,M,1.7,'d')
 else:
  a.ci(xf(l),xf(dif),xf(u),y,B,'d',5.1)
 a.t(1031,y+5,f'{fmt(dif)}  [{fmt(l,2,False)}, {fmt(u,2,False)}]',15.4,B if l>0 else I,1,'r')
a.l(5,999,648,999,H);a.l(678,999,1031,999,H)
a.t(5,1025,'The gap can reflect both limited information and fitting error.',15.6,M)
a.t(679,1025,'Positive values favour D24',15.4,B,1)
a.arr(893,1019,1028,1019,B,1.7,9)
close()
a.end()
