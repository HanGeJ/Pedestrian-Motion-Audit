"""Figure 4. Conceptual geometry and paired summaries from the archived endpoint bands."""
from ink import *
from poses import person
a=Paper(4,1095,'Large endpoint errors change the ranking in Spanish groups and Eindhoven')
rows=data('Fig4_')
dom=['station','solo','spain','japan']
def series(d):
 return sorted((r for r in rows if r['domain']==d),key=lambda r:int(r['band']))
def ellipse(x,y,rx,ry,fill,c='none',w=0):
 a.a(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{c}" stroke-width="{w}"/>')
def grad(name,c,d,x=0,y=1):
 a.a(f'<defs><linearGradient id="{name}" x1="0%" y1="0%" x2="{100*x}%" y2="{100*y}%"><stop offset="0%" stop-color="{c}"/><stop offset="100%" stop-color="{d}"/></linearGradient></defs>')
def pin(x,y,c,scale=1,split=False):
 a.a(f'<g transform="translate({x} {y}) scale({scale})">')
 ellipse(1,2,13,4.9,'#A2B9C6')
 ellipse(0,0,9,3.7,W,c,1.7)
 a.path('M0 0 C-4 -9 -17 -20 -17 -31 A17 17 0 1 1 17 -31 C17 -20 4 -9 0 0Z',W,2,'',c)
 if split:
  a.path('M0 -1 C5 -10 16 -20 16 -31 A16 16 0 0 0 0 -47Z','none',0,'',O)
 a.dot(0,-31,8,W)
 a.a('</g>')
def target(x,y,r,q=1):
 for k,m in enumerate([4,2,1,.5]):
  ellipse(x,y,m*r,m*r*q,palette[3-k],'#7AABA9' if k<2 else '#367E79',1.15)
def cubic(p0,p1,p2,p3,t):
 return tuple(round((1-t)**3*n + 3*(1-t)**2*t*m + 3*(1-t)*t*t*j + t**3*k,3)for n,m,j,k in zip(p0,p1,p2,p3))
palette=['#228A83','#71B5AF','#B1DBD3','#DEEFEA','#F3F7F8']
a.h1(5,22,'a','Grouping by endpoint error')
for x,txt,c,sh in [(312,'Illustrative reference',I,'d'),(539,'Rule',O,'s'),(617,'D24',B,'o')]:
 a.l(x,16,x+20,16,c,3.2)
 a.dot(x+10,16,5.3,c,W,1.1,sh)
 a.t(x+26,21,txt,15.4,c,1)
a.l(677,3,677,277,G,1.4)
a.a('<g transform="translate(13 1) scale(0.93)">')
# Orthographic plan on a pavement. Distances use the same ground scale in both directions.
grad('pavement','#F7FAFB','#E6EFF3',.5,1)
grad('edge','#ACC2CE','#819FAC',0,1)
q=.46
th=8*pi/180
scale=45
def proj(x,y):
 return (80+scale*(x*cos(th)-y*sin(th)),48+q*scale*(x*sin(th)+y*cos(th)))
bounds=[proj(0,0),proj(13,0),proj(13,9.5),proj(0,9.5)]
aa,bb,cc,dd=bounds
a.poly([(x+2,y+12)for x,y in bounds],'none',0,'',P,True)
for p,r,c in [(bb,cc,'#547788'),(cc,dd,'url(#edge)')]:
 a.poly([p,r,(r[0],r[1]+8),(p[0],p[1]+8)],'none',0,'',c,True)
a.poly(bounds,'#8CAAB9',1.4,'','url(#pavement)',True)
for i in range(1,13):
 a.l(*proj(i,0),*proj(i,9.5),'#D1DEE5',1)
 x,y=proj(i,9.5)
 a.l(x,y,x,y+8,'#768F9F',.85)
for i in range(1,10):a.l(*proj(0,i),*proj(13,i),'#D1DEE5',1)
# Tactile paving at the far edge. The dots are surface texture only.
for i in range(13):
 a.poly([proj(i+.02,.07),proj(i+.98,.07),proj(i+.98,.51),proj(i+.02,.51)],'none',0,'','#CFDEE5',True)
 for j in range(6):
  for k in range(2):ellipse(*proj(i+.105+j*.16,.196+.175*k),1.48,.86,'#95B1BF')
# Error contours are centered on the illustrative arrival, independent of the forecasts.
cx,cy=356,172
gx,gy=577,218
sx,sy=87,204
target(cx,cy,scale,q)
a.l(cx,cy,gx,gy,W,7)
a.arr(cx,cy,gx-7,gy-1.5,T,3.1,11.5,'8 5')
# The projected ray crosses the rings in the same ground metric as the axes.
miss=math.hypot(gx-cx,(gy-cy)/q)/scale
assert miss>4
for radius in [.5,1,2,4]:
 frac=radius/miss
 xx,yy=cx+frac*(gx-cx),cy+frac*(gy-cy)
 a.dot(xx,yy,3.85,W,T,1.75)
# The reference walk and two forecasts start together. Forecasts share the same end.
for c,sh,p1,p2,p3 in [(B,'o',(212,59),(425,13),(gx,gy)),(O,'s',(197,248),(383,241),(gx,gy)),(I,'d',(197,166),(252,117),(cx,cy))]:
 curve=lambda t:cubic((sx,sy),p1,p2,p3,t)
 pts=[curve(j/96)for j in range(97)]
 a.poly(pts,W,6.6)
 a.poly(pts,c,3.4)
 for j in range(1,12):a.dot(*curve(j/12),4.65,c,W,1.15,sh)
ellipse(sx,sy+1,32,6.5,'#C1D4DE')
person(a,sx-13,sy-2,91,T,2)
a.dot(sx,sy+1,5.5,I,W,1.4)
a.t(sx-1,228,'Start',16.2,I,1,'m')
pin(cx,cy,I,.78)
pin(gx,gy,B,.92,True)
a.t(356,117,'Reference end',16.2,I,1,'m')
a.l(cx,121,cx,130,M,1.1)
a.poly([(462,194),(448,218),(437,218)],T,1.3)
a.dot(462,cy+(gy-cy)*(462-cx)/(gx-cx),3,T)
a.t(377,224,'Miss over 4 m',16.2,'#00655E',1,'m')
a.t(645,255,'Shared forecast end',16.2,I,1,'r')
a.l(gx,gy+7,gx,234,M,1.1)
a.a("</g>")
# Error rings use the projected ground metric.
a.t(5,287,'Distance from the reference end',15.5,M)
for j,cut in enumerate(['0.5 m','1 m','2 m','4 m']):
 x=294+j*91
 a.dot(x,282,7,palette[j],'#498D8B',1)
 a.t(x+14,287,cut,15.5,I,1)
# Independent close-up illustrating that changing direction and being close are distinct.
a.t(697,22,'A smaller miss can hide a larger turn',17.6,I,1)
a.t(697,50,'Schematic turn at three positions',15.4,M)
t1,t2,t3=727,852,987
levels=[(176,165,154),(145,145,207),(89,78,67)]
for x in [t1,t2,t3]:
 a.l(x,63,x,211,G,1.15,'3 4')
a.box(t2-9,68,18,134,'#E2F1EF')
a.l(t2,78,t2,165,T,1.6)
for v in [78,145,165]:
 a.l(t2-7,v,t2+7,v,T,1.6)
# Headings are compared using the turn between successive velocity vectors.
r=32;theta=math.atan2(62,135)
a.path(f'M{t2} 145 L{t2+r} 145 A{r} {r} 0 0 1 {t2+r*cos(theta)} {145+r*sin(theta)} Z','none',0,'',tint(O,.76))
a.path(f'M{t2+r} 145 A{r} {r} 0 0 1 {t2+r*cos(theta)} {145+r*sin(theta)}',O,2.2)
a.l(t2,145,t3+21,145,O,1.65,'5 4')
for j,(yy,co,sh) in enumerate(zip(levels,[I,O,B],['d','s','o'])):
 xy=list(zip([t1,t2,t3],yy))
 a.poly(xy,co,3.25)
 for (xx,yy),(u,v) in zip(xy,xy[1:]):
  a.arr(xx+.38*(u-xx),yy+.38*(v-yy),xx+.58*(u-xx),yy+.58*(v-yy),co,2.5,11)
 for x,y in xy:a.dot(x,y,5.25,co,W,1.1,sh)
a.t(703,109,'Larger miss',15.4,B,1)
a.t(703,128,'Same turn',15.4,B)
a.t(877,115,'Smaller miss',15.5,O,1)
a.t(877,135,'Larger turn',15.4,O)
a.l(837,167,804,195,I,1.15)
a.t(763,211,'Reference',15.5,I,1)
for x,n in [(t1,'Before'),(t2,'Midpoint'),(t3,'After')]:
 a.t(x,239,n,15.3,M,0,'m')
a.t(697,287,'Two schematics at different scales',15.2,M)
a.l(5,297,1034,297,H,1.6)
# Within-band means. All counts denote window–seed pairs, not independent people.
sp=series('spain')
N=sum(int(r['N'])for r in sp);n=int(sp[-1]['N'])
assert (N,n)==(12960,3963)
a.h1(5,325,'b','Spanish groups by observed endpoint error')
a.t(1034,324,'4,320 windows × 3 seeds    /    12,960 pairs',16.4,I,1,'r')
a.t(6,354,'Final miss',15.6,M,1)
a.t(165,354,'Pairs',15.6,M,1,'m')
a.t(450,354,'Position error difference (cm)',16.1,I,1,'m')
a.t(879,354,'Turn error difference (degrees)',16.1,I,1,'m')
a.box(4,510,1031,35,tint(O,.94))
a.l(251,340,251,570,G)
a.l(673,340,673,570,G)
xb=lambda x:462+4.46*x
xt=lambda x:732+106*x
for func,tex,xx in [(xb,[-30,-15,0,15,30],''),(xt,[0,1,2],'°')]:
 for v in tex:
  x=func(v)
  a.l(x,364,x,547,I if v==0 else G,1.5 if v==0 else 1.2)
  a.t(x,567,fmt(v,0,False)+xx,15,M,0,'m')
bands=['Under 0.5 m','0.5–1 m','1–2 m','2–4 m','4 m or more']
for j,r in enumerate(sp):
 y=383+j*36
 a.dot(14,y,7.15,palette[j],'#498D8B',1)
 a.t(29,y+5,bands[j],16.25,I,j==4)
 a.t(165,y+5,f"{int(r['N']):,}",15.9,I,j==4,'m')
 a.box(196,y-4,46*int(r['N'])/max(int(x['N']) for x in sp),8,tint(T,.28))
 for f,k in [(xb,'ADE_gain'),(xt,'turn_gain')]:
  v=float(r[k]);x=f(v);c=B if v>0 else O
  a.l(f(0),y,x,y,tint(c,.44),7.8)
  a.dot(x,y,6.65,c,W,1.45,'o' if v>0 else 's')
  if f==xb: a.t(x+(12 if v>0 else -12),y+5.5,fmt(v),16.5,c,1,'s' if v>0 else 'r','stroke="white" stroke-width="4" paint-order="stroke"')
  else:a.t(x+12,y+5,fmt(v)+'°',16.05,c,1)
a.t(6,596,'Minimum jerk minus D24',15.6,I,1)
for x,txt,c,sh in [(249,'Rule has lower error',O,'s'),(475,'D24 has lower error',B,'o')]:
 a.dot(x,590,6,c,'none',0,sh);a.t(x+13,596,txt,15.6,c,1)
a.t(1033,596,'Bands use the observed future.',15.55,M,0,'r')
a.l(4,610,1034,610,H,1.55)
# Areas encode signed contributions on identical horizontal and vertical scales.
a.h1(5,638,'c','The largest misses tip the balance')
# A compact dimension key explains how each shaded area contributes.
a.ticks(407,633,434,633,I)
a.t(443,638,'Share of pairs',15.6,M)
a.l(582,624,582,642,I,1.8)
for yy in (624,642):a.l(577,yy,587,yy,I,1.5)
a.t(595,638,'Mean ADE gap (cm)',15.6,M)
a.box(768,624,31,18,tint(I,.79),M,1.35)
a.t(807,638,'Area gives the contribution',15.6,I,1)
a.l(520,655,520,861,G,1.45)
def contribution(key,name,x):
 bands=series(key)
 totals=[sum(int(r['N']) for r in subset) for subset in (bands[:4],bands[4:])]
 assert totals=={'spain':[8997,3963],'station':[33249,2751]}[key]
 N=sum(totals)
 # gain is the original sum of paired differences in cm, before rounding.
 sums=[sum(float(r['gain'])for r in subset)for subset in (bands[:4],bands[4:])]
 for r in bands:assert math.isclose(float(r['gain'])/int(r['N']),float(r['ADE_gain']),abs_tol=1.e-8)
 share=[k/N for k in totals]
 m=[z/k for z,k in zip(sums,totals)]
 c=[z/N for z in sums]
 assert m[0]>0 and m[1]<0 and sum(c)<0
 width=485
 h=2.60
 y=749
 split=x+width*share[0];end=x+width
 a.t(x,668,name,17.3,I,1)
 if key=='station':a.t(x+100,668,'Jerk / B-fit by fold',15.6,M,1)
 else:a.t(x+149,668,'Minimum jerk',15.6,M,1)
 a.t(end,668,f'{N:,} window–seed pairs',15.5,M,0,'r')
 # For the narrow Eindhoven rectangle place the percentage outside the bracket.
 for j,(left,right,col,label) in enumerate([(x,split,B,'Below 4 m'),(split,end,O,'4 m or more')]):
  top=y-h*m[j];mid=(left+right)/2
  narrow=right-left<120
  a.box(left,min(y,top),right-left,abs(y-top),col)
  mark=f'{label}   {share[j]*100:.2f}%'
  if narrow:
   a.t(end-49,700,mark,15.55,col,1,'r')
   a.l(end-42,695,mid,695,col,1.35)
   a.l(mid,695,mid,706,col,1.35)
  else:
   a.t(mid-(63 if key=='station' and j==0 else 0),700,mark,15.55,col,1,'m')
  a.ticks(left+1,709,right-1,709,col)
  if j==0:
   if key=='spain':a.t(mid,(top+y)/2+5.6,fmt(m[j])+' cm',16.65,W,1,'m')
   else:
    a.t(mid,736,fmt(m[j])+' cm',16.65,col,1,'m')
    a.l(mid,740,mid,y-1.8,col,1.2)
  elif narrow:
   a.t(left-26,(top+y)/2+5.6,fmt(m[j])+' cm',16.65,col,1,'r')
   a.l(left-19,(top+y)/2,left,(top+y)/2,col,1.5)
  else:
   a.t(mid,(top+y)/2+5.6,fmt(m[j])+' cm',16.65,W,1,'m')
 a.l(x-4,y+.6,end+4,y+.6,I,.76)
 a.dot(x+6,779,5.3,B);a.t(x+20,784,f'{totals[0]:,} pairs below 4 m',15.5,M)
 a.dot(x+6,802,5.3,O,shape='s');a.t(x+20,807,f'{totals[1]:,} pairs at 4 m or more',15.5,M)
 a.t(x,850,'Contribution (cm)',15.4,I,1)
 a.dot(x+151,845,5.9,B);a.t(x+164,851,fmt(c[0]),17.3,B,1)
 a.dot(x+232,845,5.9,O,shape='s');a.t(x+245,851,fmt(c[1]),17.3,O,1)
 a.arr(x+309,845,x+341,845,M,1.75,8)
 a.t(x+352,850,'Overall',15.45,I,1)
 a.t(end,851,fmt(sum(c))+' cm',17.3,I,1,'r')
contribution('spain','Spanish groups',14)
contribution('station','Eindhoven',542)
a.l(5,868,1034,868,H,1.55)
# Keep a qualitative strip of all settings and name the methods selected by fold.
a.h1(5,897,'d','Position rankings vary by band')
for x,s,col,sh in [(432,'Rule',O,'s'),(524,'D24',B,'o')]:
 a.dot(x,891,5.95,col,'none',0,sh);a.t(x+13,897,s,15.7,col,1)
a.t(1034,897,'D24 has lower mean turn error in all 20 cells',15.8,M,0,'r')
a.t(6,927,'Walks',15.55,M,1)
a.t(152,927,'Selected rule',15.55,M,1)
a.t(152,948,'by fold',14.9,M)
a.t(477,927,'Position by endpoint error',16.7,I,1,'m')
a.t(849,927,'Turn by endpoint error',16.7,I,1,'m')
for k,xc in enumerate([477,849]):
 for j,t in enumerate(['<0.5 m','0.5–1','1–2','2–4','≥4 m']):
  a.t(xc+(j-2)*71,948,t,15.05,M,0,'m')
a.l(664,911,664,1070,G,1.45)
a.l(4,957,1034,957,G,1.35)
for j,(d,domain,rule) in enumerate(zip(dom,['Eindhoven','Spain, solo','Spain, groups','Japan, groups'],['Jerk / B-fit','Constant turn','Minimum jerk','Minimum jerk'])):
 Y=974+j*27
 if j in [0,2]:a.box(4,Y-12.5,277,25,tint(B,.952))
 a.t(6,Y+5,domain,15.6,I,1)
 a.t(152,Y+5,rule,15.35,M)
 for n,t in enumerate(series(d)):
  for k,(xc,key) in enumerate([(477,'ADE_gain'),(849,'turn_gain')]):
   co,sh=(B,'o') if float(t[key])>0 else (O,'s')
   xx=xc+(n-2)*71
   a.box(xx-34,Y-12.4,68,24.8,tint(co,.92 if co==B else .858))
   a.dot(xx,Y,6.8,co,W,1,sh)
a.l(5,1068,1035,1068,H,1.15)
a.t(5,1088,'Eligible turns',15.6,I,1)
a.t(123,1088,'Both reference speeds ≥0.30 m/s. At Eindhoven, 34.5% of turns qualify below 0.5 m and 91.5% at ≥4 m.',15.55,M)
a.end()
