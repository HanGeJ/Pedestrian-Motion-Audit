"""Draw Supplementary Fig. 6 with Python 3, Inkscape and Liberation Sans.

FigS6_SocialVAE.csv contains the two matched rows for each benchmark in
Supplementary Table 5, in the original units. The three paths on the left are
an illustration in arbitrary drawing units. They are independent of the
benchmark records on the right.
"""
from pathlib import Path
import csv, html, math, os, subprocess
from math import sin, cos, pi

base=Path(__file__).resolve().parent
I='#13334C';M='#435E73';G='#CDDCE4';H='#91A8BA';P='#EEF4F6';W='#FFFFFF';O='#D54E22';B='#1864AA';T='#00877B';V='#8053AB';Y='#D79922';D='#9C371B'
def tint(a,b=.5,t=W):
 return '#'+''.join(f'{round(int(a[i:i+2],16)*(1-b)+int(t[i:i+2],16)*b):02x}'for i in (1,3,5))
class Paper:
 def __init__(s,no,h,title):
  s.no=no;s.h=h;s.el=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="183mm" height="{183*h/1040}mm" viewBox="0 0 1040 {h}"><title>{html.escape(title)}</title>']
  s.box(0,0,1040,h,W)
 def a(s,txt):s.el.append(txt)
 def box(s,x,y,w,h,f,c='none',sw=0,r=0):s.a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" rx="{r}" stroke="{c}" stroke-width="{sw}"/>')
 def t(s,x,y,v,z=15.4,c=I,b=0,align='s',attrs=''):
  an={'s':'start','m':'middle','r':'end'}[align]
  s.a(f'<text x="{x}" y="{y}" font-family="Liberation Sans, Arial, sans-serif" font-size="{z}" font-weight="{700 if b else 400}" fill="{c}" text-anchor="{an}" {attrs}>{html.escape(str(v))}</text>')
 def path(s,d,c=M,w=1.5,da='',f='none',at=''):s.a(f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{da or "none"}" stroke-linecap="round" stroke-linejoin="round" {at}/>')
 def l(s,x,y,u,v,c=G,w=1.35,d=''):s.path(f'M{x} {y}L{u} {v}',c,w,d)
 def poly(s,xy,c=M,w=1.6,da='',f='none',close=False):
  s.path('M'+' L'.join(f'{x:.4f} {y:.4f}'for x,y in xy)+(' Z' if close else ''),c,w,da,f)
 def dot(s,x,y,r,c,edge='none',sw=0,shape='o'):
  if shape=='s':s.box(x-.91*r,y-.91*r,1.82*r,1.82*r,c,edge,sw)
  elif shape=='d':s.poly([(x,y-r*1.2),(x+1.2*r,y),(x,y+1.2*r),(x-1.2*r,y)],edge,sw,'',c,True)
  elif shape=='t':s.poly([(x,y-r*1.27),(x+1.16*r,y+r*.88),(x-1.16*r,y+r*.88)],edge,sw,'',c,True)
  else:s.a(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{edge}" stroke-width="{sw}" fill="{c}"/>')
 def arr(s,x,y,u,v,c=I,w=2,tip=9,da=''):
  q=math.atan2(v-y,u-x);f=cos(q);g=sin(q);s.l(x,y,u-f*tip/2,v-g*tip/2,c,w,da)
  s.poly([(u,v),(u-f*tip-g*tip*.42,v-g*tip+f*tip*.42),(u-f*tip+g*tip*.42,v-g*tip-f*tip*.42)],c,.5,'',c,True)
 def end(s,suffix=''):
  root=base.parent/'fig'
  p=root/f'fig{s.no}{suffix}.svg'
  p.write_text('\n'.join(s.el+['</svg>']),encoding='utf8')
  subprocess.run(['inkscape',str(p),'--export-filename='+str(p.with_suffix('.pdf'))],check=True,env=dict(os.environ, SOURCE_DATE_EPOCH='1798329600', TZ='UTC'))
def fmt(z,d=2,sign=True):
 return (('+'if sign and z>0 else '')+f'{z:.{d}f}').replace('-','−')
def walker(a,x,y,size,c,phase=0):
 # Schematic side elevation. Anatomical proportions in hundredths of standing height.
 a.a(f'<g transform="translate({x} {y}) scale({size/100.})">')
 b=tint(c,.27);dark=tint(c,.28,'#061D30')
 def limb(xs,co,radii):
  for (x,y),(u,v),r,R in zip(xs[:-1],xs[1:],radii[:-1],radii[1:]):
   q=math.atan2(v-y,u-x);u0=sin(q);v0=-cos(q)
   a.poly([(x+u0*r,y+v0*r),(u+u0*R,v+v0*R),(u-u0*R,v-v0*R),(x-u0*r,y-v0*r)],'none',0,'',co,True)
   a.dot(x,y,r,co);a.dot(u,v,R,co)
 p=phase
 def arm(s,col):
  j=math.sin(phase)*s; e=(2-10*j,-61+abs(j)*2);hand=(e[0]+5-9*j,e[1]+15-4*abs(j))
  limb([(2,-78),e,hand],col,[4,3.1,1.62]);a.dot(hand[0]+.1,hand[1]+1.1,2.34,col)
 def leg(s,col):
  j=math.sin(p)*s;q=math.cos(p)*s
  k=(j*11+max(0,q)*8,-28-3*abs(j)-4*max(0,q))
  foot=(j*23-6*max(0,q),-4-6*max(0,q)-max(0,-j)*3)
  limb([(0,-51),k,foot],col,[6.1,4,2.15])
  a.a(f'<g transform="translate({foot[0]} {foot[1]}) rotate({max(0,-j)*27-10*max(0,j)})">');a.path('M-2 -1 Q1 -2 3 0 L9 2 Q11 4 8 4 L-2 4 Z',col,.6,'',col);a.a('</g>')
 arm(-1,b);leg(-1,b);leg(1,c)
 a.path('M-7 -50 Q-6 -58 -7 -69 Q-7 -81 1 -84 L4 -88 L9 -86 L7 -81 Q13 -74 9 -68 L6 -61 L7 -49 Q0 -45 -7 -50Z',c,.7,'',c)
 a.path('M0 -89 Q-2 -95 2 -99 Q6 -102 11 -99 Q14 -97 13 -94 L15 -91 L13 -90 Q13 -85 9 -86 L4 -86Z',c,1,'',c)
 a.path('M1 -96 Q-7 -99 -8 -91 Q-9 -87 -14 -88 Q-8 -84 -4 -90 L1 -92 Z',c,.6,'',c)
 a.path('M-6 -78 Q-11 -80 -13 -74 L-15 -62 Q-13 -59 -8 -61 L-4 -76Z',dark,.7,'',dark)
 arm(1,dark)
 a.a('</g>')

a=Paper('S6',274,'The role of candidate reselection')
a.t(7,23,'A new search can change which endpoint wins',18.6,I,1)
a.l(665,6,665,270,G)
a.t(677,25,'ADE change after replacement',17.7,I,1)
a.t(680,53,'Rule C minus SocialVAE',15.4,M)

def example():
    # A constant incoming velocity gives unit persistence in rule C.
    # The minimum-acceleration solution uses 12 discrete future steps.
    n=12
    v0=-23
    t=[i/n for i in range(n+1)]
    ref=[(157*u,-66*u-24*sin(pi*u)) for u in t]
    original=[]
    replacements=[]
    for endpoint,bend in [(-87,-26),(-46,33),(4,-18)]:
        original.append([(157*u,endpoint*u+bend*sin(pi*u)) for u in t])
        scale=(endpoint-n*v0)/sum(i*i for i in range(1,n+1))
        v,y=v0,0
        path=[(0,0)]
        for i in range(1,n+1):
            v+=(n-i+1)*scale
            y+=v
            path.append((157*t[i],y))
        assert abs(y-endpoint)<1e-10
        replacements.append(path)
    def ade(path):
        return sum(math.hypot(x-u,y-v) for (x,y),(u,v) in zip(path[1:],ref[1:]))/n
    k=min(range(3),key=lambda i:ade(original[i]))
    j=min(range(3),key=lambda i:ade(replacements[i]))
    assert k==0 and j==1
    assert ade(replacements[j])<ade(original[k])<ade(replacements[k])
    return ref,original,replacements,[k,k,j]

measured,original,replaced,winners=example()
for j,title in enumerate(['Original paths','Keep endpoint 1','Search again']):
    x=8+j*218
    a.t(x+90,64,title,16.4,I,1,'m')
    def shift(points):
        return [(x+19+u,204+v) for u,v in points]
    paths=[shift(p) for p in (original if j==0 else replaced)]
    ref=shift(measured)
    k=winners[j]
    c=B if j==0 else O
    a.poly(paths[k]+ref[::-1],'none',0,'',tint(c,.84))
    for q in [i for i in range(3) if i!=k]+[k]:
        p=paths[q]
        a.poly(p,c if k==q else H,3.4 if k==q else 1.6)
        if k==q:
            for u in [2,5,7,10]:
                a.l(*p[u],*ref[u],c,1.25)
                a.dot(*p[u],3.45,c,W,.6)
        xx,yy=p[-1]
        a.dot(xx+4,yy,11.2,c if q==k else W,c if q==k else H,1.45)
        a.t(xx+4,yy+5.1,q+1,14.6,W if q==k else M,1,'m')
    a.poly(ref,I,2.15,'6 4')
    a.dot(*ref[-1],3.9,I)
    walker(a,x+13,189,43,I,1.12)
    a.dot(x+19,204,5,I)
    if j<2:
        a.arr(x+195,92,x+217,92,I,1.8)
a.l(11,250,45,250,I,2,'6 4')
a.t(55,255,'Recorded walk',15.4,I)
a.l(202,250,236,250,B,3)
a.t(246,255,'Original winner',15.4,B,1)
a.l(397,250,431,250,O,3)
a.t(441,255,'Replacement',15.4,O,1)

with (base/'data'/'FigS6_SocialVAE.csv').open(encoding='utf-8-sig',newline='') as f:
    records=list(csv.DictReader(f))
assert len(records)==4
for j,(ds,lab,unit,mult,precision) in enumerate([('ETH','ETH/UCY','cm',100,2),('SDD','SDD','px',1,3)]):
    rows={r['metric']:r for r in records if r['ds']==ds}
    assert set(rows)=={'ref','best'}
    for row in rows.values():
        assert (row['model'],row['N'],row['K'],row['draws'])==('SocialVAE',['33643','2715'][j],'20','3')
        assert row['unit']==['m','px'][j]
        assert abs(float(row['C'])-float(row['Orig'])-float(row['C_Orig']))<1e-12
    assert rows['ref']['Orig']==rows['best']['Orig']
    u,v=[mult*float(rows[p]['C_Orig']) for p in ('ref','best')]
    assert v<0<u
    y=121+j*100
    a.t(680,y-29,lab,16,I,1)
    a.t(1032,y-29,'Ranking reverses',15.7,T,1,'r')
    a.t(680,y,fmt(u,precision)+' '+unit,18.6,B,1)
    a.arr(794,y-6,891,y-6,M,1.85)
    a.t(1033,y,fmt(v,precision)+' '+unit,18.6,O,1,'r')
    a.t(680,y+22,'Keep index',14.8,M)
    a.t(1033,y+22,'New search',14.8,M,0,'r')
a.end()
