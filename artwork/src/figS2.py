from ink import *
from poses import person
a=Paper("S2",994,'Within-session and within-person rankings')
rows=data('group_means')
a.t(5,22,'Position and speed favour different paths',20.5,I,1)
a.dot(501,16,7,O,'none',0,'s');a.t(516,22,'Minimum jerk',17,O,1)
a.dot(683,16,7,B);a.t(698,22,'Learned decoder',17,B,1)
a.t(1033,22,'One column per group',15.4,M,0,'r')
a.l(5,46,1035,46,H)
for j in range(2):
 y=85+460*j
 a.h1(5,y,'ab'[j],['Spain   /   11 group sessions','EPFL Terrace   /   9 people'][j])
 a.t(1030,y,['4,320 windows   •   withheld times','528 windows   •   second camera'][j],16,M,0,'r')
 ids=[r for r in rows if int(r['view'])==j and r['decoder']=='D24']
 xx=lambda i:213+66*i if not j else 217+81*i
 a.t(6,y+48,['Session','Person'][j],16,I,1)
 a.t(6,y+125,'Windows',15.8,I,1)
 a.t(1020,y+123,'Decoder',15,M,1,'r')
 a.t(1020,y+144,'wins',15,M,1,'r')
 for i,r in enumerate(ids):
  x=xx(i);nn=int(r['windows'])
  a.t(x,y+49,i+1,16.4,I,1,'m')
  a.box(x-17,y+104-nn*42/[576,138][j],34,nn*42/[576,138][j],tint(T,.36))
  a.t(x,y+126,nn,15.4,M,0,'m')
  if i%2==0:a.box(x-22,y+147,44,272,P)
 a.l(185,y+104,905,y+104,G)
 for k,model in enumerate(('D24','J24')):
  a.t(6,y+163+145*k,model,18,I,1)
  for l,m in enumerate(['ADE_cm','speed_cm_s','turn_deg','vector_cm_s']):
   yy=y+182+145*k+l*27.5
   a.t(6,yy+6,['Position','Speed','Turn','Velocity vector'][l],15.6,I)
   d=[float(r[m]) for r in rows if int(r['view'])==j and r['decoder']==model]
   assert len(d)==len(ids)and 0 not in d
   for i,v in enumerate(d):
    x=xx(i);a.dot(x,yy,9.8,B if v>0 else O,W,1.35,'o' if v>0 else 's')
   a.t(991,yy+5,f'{sum(v>0 for v in d)} / {len(d)}',16.5,B,1,'m')
  if k==0:a.l(6,y+290,1031,y+290,G)
 if not j:a.l(6,516,1031,516,H)
a.end()
