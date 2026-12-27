"""Two measured forecasts, a reference construction and paired group summaries."""
from ink import *
from concourse import walk,gradient,oval
sys.path.insert(0,str(base.parent/'records'))
from verify import recover,example,values
rows=recover()
meas,net,rule,guide,case=example()
a=Paper(2,1140,'Changing the scoring reference reverses the position ranking')
R='#945D0A';jade='#007B6B';nav='#092B42'
scenarios=[('As issued',V,'s','raw'),('Drift removed',T,'o','center'),('Drift reversed',R,'d','reflect')]
def sample(x,y,s,c,k):
 a.l(x,y,x+29,y,c,2.9,('5 4' if k=='t' else ''));a.dot(x+14,y,5.3,c,W,1,k);a.t(x+38,y+5,s,15.8,c,1)
def marker(x,y,c):
 a.path(f'M{x} {y} q-11 -14 -11 -20 a11 11 0 1 1 22 0 q0 6 -11 20Z',W,1.1,'',c);a.dot(x,y-20,4.1,W)
def lock(x,y):
 a.path(f'M{x-5} {y-2}v-5a5 5 0 0 1 10 0v5',I,2.2)
 a.box(x-8,y-3,16,12,I,r=2);a.dot(x,y+1.5,1.8,W);a.l(x,y+2,x,y+5,W,1.5)
a.h1(4,23,'a','Recorded example   |   A rank reversal in a Spanish group walk')
lock(724,16);a.t(744,22,'Both forecasts stay in place',16,I,1)
for x,l,c,sh in [(8,'Recorded walk',nav,'o'),(208,'Minimum jerk',O,'s'),(399,'D24',B,'d'),(511,'Shifted reference',jade,'t')]:sample(x,51,l,c,sh)
a.clock(806,51,.5,M,11);a.t(826,57,'Rings mark 2.4 s',15.6,M,1)
a.l(520,72,520,470,G)
def show(k):
 left=7+k*522;scale=65.7
 def pt(q):return left+54-scale*q[1],178-scale*q[0]
 a.t(left+6,92,['Score against the recorded walk','Remove the shared drift from the score'][k],19.5,nav,1)
 a.box(left,103,503,313,gradient(a,'plan'+str(k),['#f5f9fa','#EBF3F5','#F6F9FA'],74))
 for j in range(7):a.l(*pt((1,-j)),*pt((-3.6,-j)),'#dae6eb',1)
 for j in range(5):a.l(*pt((1-j,.1)),*pt((1-j,-6.6)),'#d2e2e8',1)
 u,v=pt(meas[-1]);x,y=pt(net[-1])
 target=guide if k else meas
 if k:
  band=list(map(pt,meas))+list(map(pt,guide[::-1]))
  a.a('<g opacity=".38">')
  a.poly(band,'none',0,'',gradient(a,'sweep',['#DAF8F0','#8ACBBC','#38A594'],51),True)
  a.a('</g>')
  for j in [4,6,8,10,12]:
   q,r=pt(meas[j]);z,t=pt(guide[j])
   a.arr(q-6,r+7,z+8,t-9,jade if j in [6,12] else '#70B2AB',2.3 if j in [6,12] else 1.6,10,'6 4')
 else:
  a.arr(x+7,y-8,u-6,v+7,M,2.1,11,'6 5')
  a.arr(u-7,v+8,x+7,y-8,M,2.1,11,'6 5')
 mid=pt(target[6])
 for rr,co in [(net,B),(rule,O)]:
  a.l(*mid,*pt(rr[6]),W,6.4);a.l(*mid,*pt(rr[6]),co,2.7,'4 4')
 for seq,co,sh in [(meas,('#8199AD' if k else nav),'o'),(net,B,'d'),(rule,O,'s')]+([(guide,jade,'t')] if k else []):
  p=list(map(pt,seq))
  a.poly(p,W,5.5);a.poly(p,co,3.35,'6 4' if seq is guide else '')
  for j,(r,t)in enumerate(p[1:12],1):
   if j==6 and (seq is not meas or not k):a.dot(r,t,10,W,co,2.45)
   a.dot(r,t,5.2 if j==6 else 4.5,co,W,1,sh)
 x0,y0=pt(meas[0])
 walk(a,x0-12,y0-9,62,'#0F837F',k)
 a.dot(x0,y0,6.5,nav,W,1.3);a.t(left+14,210,'Start',15.5,M,1)
 a.t(u-17,v-32,'Recorded end',15,M,1,'r');marker(u,v-2,nav if not k else H);a.dot(u,v,5.4,nav if not k else H,W,1.3)
 a.dot(x,y,8,nav,W,1.2,'d');a.t(x+15,y+2,'Forecast end',15.4,nav,1)
 a.t(x+113,y-88,['4.25 m','Reference'][k],17.5,[nav,jade][k],1)
 a.t(x+113,y-68,['shared miss','shift'][k],15.4,M,1)
 a.ticks(left+21,367,left+21+scale,367,M);a.t(left+54,390,'1 m',15,M,1,'m')
 if k:
  p,q=pt(guide[5]);a.poly([(p-5,q+7),(p-24,q+34),(left+20,q+34)],jade,1.35)
  a.t(left+20,q+54,'For scoring only',15.5,jade,1)
 color=[O,B][k];z=case['aligned' if k else 'raw']
 a.box(left,424,503,49,tint(color,.914));a.box(left,424,4,49,color)
 a.t(left+14,445,'Minimum jerk' if not k else 'D24',17.6,color,1)
 a.t(left+14,464,'has lower ADE',15.3,color)
 a.t(left+211,442,'Rule − D24',14.95,nav,1,'m')
 a.t(left+211,466,fmt(z[1]-z[0])+' cm',21.5,color,1,'m')
 a.t(left+313,445,'Rule',15,O,1);a.t(left+313,464,'D24',15,B,1)
 for j in [0,1]:a.t(left+484,445+j*19,f'{z[1-j]:.2f} cm',15.4,B if j else O,1,'r')
show(0);show(1)
a.box(4,484,1032,32,P)
a.box(4,484,5,32,T)
a.t(17,506,'Geometric example   |   Both forecasts miss by 1.20 m',17,I,1)
a.t(1028,506,'Straight walk in Fig. 1f   ·   Halfway at 2.4 s',15.8,M,1,'r')
a.a('<g transform="translate(0 26)">')
a.h1(4,514,'b','Moving the reference along the path')
a.t(584,514,'Distances at 2.4 s',15.3,M,0,'r')
a.l(598,498,598,725,G)
for x,s,c,k in [(12,'Slow start',O,'s'),(166,'Uniform drift',B,'d'),(340,'Reference',T,'t')]:sample(x,540,s,c,k)
# Scale along the line in Fig. 1f. The reference alone moves.
xx=lambda t:185+252*(t-2.2)
for s in [2.2,2.4,3,3.6]:
 x=xx(s);a.t(x+( -2 if s==2.2 else 2 if s==2.4 else 0),572,'%.2f'%s,15,I,1,'m');a.l(x,579,x,707,G,1,'4 4')
a.t(9,572,'Position (m)',15.5,M,1)
for j,((label,c,shape,key),val) in enumerate(zip(scenarios,[2.4,3,3.6])):
 yy=599+j*50
 a.t(9,yy+4,label,15.3,c,1)
 a.l(161,yy,572,yy,H,1.2)
 for t,col,sh,sign in [(2.2,O,'s',-1),(3,B,'d',1)]:
  a.dot(xx(t),yy,6.25,col,W,.8,sh)
  if abs(t-val)>.001:a.ticks(xx(t),yy+sign*10,xx(val),yy+sign*10,col)
  a.t((xx(t)+xx(val))/2+(29 if val==t else 0),yy+(-14 if sign<0 else 23),f'{abs(t-val):.2f}',14.9,col,1,'m')
 a.dot(xx(val),yy+9,6.7,T,W,.7,'t')
# Direction circle at a fixed length.
a.h1(614,514,'c','Overshooting can favour a slow start')
a.t(616,542,'Each point on the circle is a possible endpoint error',15.3,M)
x,y,r=790,634,72
u=x+2*r/3;v=(r*r-(2*r/3)**2)**.5
a.dot(x,y,r,tint(B,.9),B,2.7)
a.path(f'M{u} {y-v}A{r} {r} 0 0 1 {u} {y+v}',O,3.3,'',tint(O,.77))
a.l(x,y-83,x,y+84,H,1.3);a.l(x-r-18,y,x+r+21,y,H,1.3)
a.l(u,y-v-15,u,y+v+16,I,1.7,'4 4')
a.t(715,567,'Across (m)',14.8,M,0,'r')
a.t(624,626,'Reversed',15.4,B,1)
a.t(885,629,'As issued',15.5,O,1);a.t(904,648,'Forward (m)',14.8,M)
a.t(891,583,'Slow start',15.5,O,1);a.t(891,601,'closer',15.5,O,1)
a.t(632,679,'Uniform',15.3,B,1);a.t(632,698,'drift closer',15.3,B,1)
a.arr(x,y,x+r-2,y,O,2.5,10);a.arr(x,y,x-r+3,y,B,2.5,10)
a.dot(x,y,4,I);a.dot(x-r,y,5,B,W,.8,'d');a.dot(x+r,y,5.4,O,W,.8,'s')
for dy in [v,-v]:a.dot(u,y+dy,5,W,I,1.65)
a.l(850,594,884,579,O,1.1);a.l(721,671,700,682,B,1.1)
a.t(876,684,'Tie at +0.80 m',15.4,I,1); a.t(876,703,'along the path',15.05,M)
a.poly([(u+3,y+v-1),(857,681),(870,681)],I,1.55)
a.t(x-6,y+18,'0',15,M,0,'r')
a.t(693,652,'−1.20',14.9,M,0,'m')
a.t(886,667,'+1.20',14.9,M,0,'m')
a.l(4,738,1036,738,H,1.6)

# Grouped data behind the corrected and reflected scores.
a.l(623,750,623,1108,G)
a.h1(4,766,'d','Rule − D24 across four settings (cm)')
a.h1(636,766,'e','The cross term reverses the ranking')
for x,(lab,c,sh,_)in zip([14,145,316],scenarios):
 a.dot(x,790,6,c,W,.9,sh);a.t(x+12,795,lab,15.5,c,1)
a.t(635,795,'Spain, groups   ·   Minimum jerk − D24 (cm)',15.5,M,1)
xpos=lambda x:192+x*7.25
a.t(6,821,'Rule by setting',15.1,M,1);a.t(611,821,'Mean [95% interval]',15.1,M,1,'r')
for j in range(4):
 y=830+61*j
 if j==2:a.box(3,y,614,61,tint(T,.937))
 a.l(4,y,617,y,G,1)
for u in [-5,0,10,20,30]:
 x=xpos(u)
 a.l(x,830,x,1074,I if u==0 else G,1.35 if u==0 else 1)
 a.t(x,821,fmt(u,0,False),14.8,M,0,'m')
for n,(key,lab,method) in enumerate(zip(['station','solo','spain','japan'],['Eindhoven','Spain, solo','Spain, groups','Japan, groups'],['Jerk / B-fit','Constant turn','Minimum jerk','Minimum jerk'])):
 y=861+n*61
 a.t(6,y-3,lab,15.8,I,1);a.t(6,y+16,method,14.9,M)
 for j,(_,c,shape,k) in enumerate(scenarios):
  ob=next(g for g in rows if g['domain']==key and g['contrast']=='rule_'+k)
  lo,mu,hi=[float(ob[k])for k in ['simlo','estimate','simhi']]
  yy=y+18.5*(j-1)
  if key=='station' and k=='raw':
   # Keep the short interval on its original scale. Repeat the same
   # endpoints in an enlarged detail to the right of the zero line.
   xl,xm,xh=map(xpos,(lo,mu,hi))
   a.l(xl,yy,xh,yy,c,1.35)
   for edge in (xl,xh):a.l(edge,yy-5,edge,yy+5,c,1.25)
   a.dot(xm,yy,1.55,c,shape=shape)
   a.l(xh+6,yy,264,yy,H,1.15,'3 3')
   a.box(264,yy-10,161,20,tint(c,.94),tint(c,.64),.9,3)
   a.t(273,yy+5,'×10',14.8,c,1)
   pos=lambda z:398+10*(z-xpos(0))
   a.ci(pos(xl),pos(xm),pos(xh),yy,c,shape,4.65)
   a.l(pos(xpos(0)),yy-7,pos(xpos(0)),yy+7,I,1.55)
   a.t(405,yy+5,'0',14.8,I,1)
  else:a.ci(xpos(lo),xpos(mu),xpos(hi),yy,c,shape,5.1)
  a.t(499,yy+5,fmt(mu),15,c,1,'r')
  a.t(612,yy+5,'['+fmt(lo,2,False)+', '+fmt(hi,2,False)+']',14.8,I,0,'r')
a.l(4,1074,616,1074,G,1)
a.t(6,1101,'Lower ADE',15.2,M,1)
a.arr(xpos(0)-3,1096,xpos(0)-49,1096,O,1.7,8)
a.t(xpos(0)-57,1101,'Rule',15.3,O,1,'r')
a.arr(xpos(0)+3,1096,xpos(0)+49,1096,B,1.7,8)
a.t(xpos(0)+57,1101,'D24',15.3,B,1)
a.t(611,1101,'One shared endpoint per pair',15.1,M,0,'r')
q=values(rows,'spain')
s=q['center'];r=q['rad'];h=q['cross'];raw=q['raw']
Y=lambda z:981-4.27*z
for u in [0,10,20,30]:
 a.l(663,Y(u),1031,Y(u),I if not u else G,1.2);a.t(657,Y(u)+5,str(u),14.7,M,0,'r')
for j,(start,end,val,lab,col)in enumerate([(0,s,s,['Drift','removed'],T),(s,r,r-s,['Denominator','change'],I),(r,raw,h,['Cross','term'],O),(0,raw,raw,['As','issued'],V)]):
 x=671+j*93;w=69
 a.box(x,min(Y(start),Y(end)),w,abs(Y(start)-Y(end)),col)
 a.t(x+w/2,Y(end)+(-10 if j<2 else 18),fmt(val),16.7,col,1,'m')
 if j<3:a.l(x+w,Y(end),x+93,Y(end),M,1.5,'4 3')
 for l,t in enumerate(lab):a.t(x+w/2,1034+l*17,t,14.9,I,1,'m')
# One marker per archived session in source order, coloured by the lower issued ADE.
obs=list(csv.DictReader((base.parent/'records'/'results'/'interaction_groups.csv').open()))
ss=[z for z in obs if z['domain']=='spain' and z['pair']=='rule']
ss.sort(key=lambda z:int(z['block']))
assert len(ss)==11 and sum(float(z['raw'])*float(z['center'])<0 for z in ss)==10
for k,z in enumerate(ss):
 x=648+17*k
 c=O if float(z['raw'])<0 else B
 a.dot(x,1093,6.2,c,W,.75,'s' if c==O else 'd')
a.t(638,1074,'Lower issued ADE',15.15,M,1)
for xx,col,sh,txt in [(800,O,'s','Minimum jerk'),(967,B,'d','D24')]:
 a.dot(xx,1069,6.2,col,W,.75,sh)
 a.t(xx+13,1074,txt,15.15,col,1)
a.t(837,1098,'Flip in 10 of 11 sessions',15.3,I,1)
a.a('</g>')
a.end()

