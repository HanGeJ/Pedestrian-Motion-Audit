"""Primitives for the motion manuscript. All distances in viewBox units; 2 units ~= 1 pt."""
from pathlib import Path
import subprocess,sys,csv,math,html,base64
from math import sin,cos,pi
base=Path(__file__).resolve().parent
def data(filename):
 entry, = (base/'data').glob(filename+'*.csv')
 with entry.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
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
 def h1(s,x,y,k,l):s.t(x,y,k,23,I,1);s.t(x+28,y,l,18.6,I,1)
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
 def ci(s,lo,m,hi,y,co,sh='o',r=6):
  s.l(lo,y,hi,y,co,2.7)
  for x in [lo,hi]:s.l(x,y-5,x,y+5,co,1.95)
  s.dot(m,y,r,co,W,1.2,sh)
 def clock(s,x,y,frac,col=I,r=12):
  s.dot(x,y,r,W,col,1.7)
  a=frac*2*pi
  if frac==1:s.dot(x,y,r-2.5,tint(col,.71))
  elif frac:s.path(f'M{x} {y} l0 {-r+2} A{r-2} {r-2} 0 {int(frac>.5)} 1 {x+(r-2)*sin(a)} {y-(r-2)*cos(a)} Z','none',0,'',tint(col,.67))
  s.l(x,y,x+.75*r*sin(a),y-.75*r*cos(a),col,1.95);s.dot(x,y,1.85,col)
 def ticks(s,x,y,u,v,c=M):s.l(x,y,u,v,c,1.7);s.l(x,y-5,x,y+5,c,1.7);s.l(u,v-5,u,v+5,c,1.7)
 def end(s,suffix=''):
  root=base.parent/'fig';root.mkdir(exist_ok=True)
  p=root/f'fig{s.no}{suffix}.svg'
  p.write_text('\n'.join(s.el+['</svg>']),encoding='utf8')
  subprocess.run(['inkscape',str(p),'--export-filename='+str(p.with_suffix('.pdf'))],check=True,stderr=subprocess.DEVNULL)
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
def focus(a,x,y,r,c):
 a.dot(x,y,r,'none',c,1.7)
 for i in range(4):
  u,v=cos(i*pi/2),sin(i*pi/2);a.l(x+u*(r-3),y+v*(r-3),x+u*(r+4),y+v*(r+4),c,1.8)

