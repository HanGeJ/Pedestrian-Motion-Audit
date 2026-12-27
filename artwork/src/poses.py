"""Schematic walker poses for the main and supplementary figures.

All paths below are drawn in PostScript points. The pavement, stopwatch, camera
housings and people are schematic. The Terrace tracks use one rigid transform
and one orthographic projection for both sets of measurements.
"""
from pathlib import Path
from html import escape
from math import cos,sin,radians,sqrt,hypot
import csv,subprocess

HERE=Path(__file__).resolve().parent
W,H=183*72/25.4,465
I,B,O,T,V='#13334C','#1864AA','#D54E22','#00877B','#8053AB'
M,G,Q,WH='#405B6E','#B8CCD5','#E3EDF1','#FFFFFF'
e=[]
put=e.append
def n(x): return str(round(x,4))
def xy(p): return ' '.join(map(n,p))
def line(a,b,c=I,w=.7,d='',op=1):
    path('M'+xy(a)+' L'+xy(b),'none',c,w,d,op)
def poly(ps,f='none',s='none',w=.6,d='',op=1,closed=True):
    path('M'+' L'.join(map(xy,ps))+(' Z' if closed else ''),f,s,w,d,op)
def path(p,f='none',s='none',w=.6,d='',op=1):
    put(f'<path d="{p}" fill="{f}" stroke="{s}" stroke-width="{n(w)}" opacity="{op}"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
def circle(x,y,r,c=I,s='none',w=.5,op=1): ellipse(x,y,r,r,c,s,w,op)
def ellipse(x,y,a,b,c,s='none',w=.5,op=1):
    put(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(a)}" ry="{n(b)}" fill="{c}" stroke="{s}" stroke-width="{n(w)}" opacity="{op}"/>')
def box(x,y,w,h,c,s='none',sw=.4,r=0):
    put(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{r}" fill="{c}" stroke="{s}" stroke-width="{sw}"/>')
def txt(x,y,t,sz=7.6,c=I,b=False,a='start',halo=0):
    p=f' stroke="#fff" stroke-width="{halo}" paint-order="stroke fill"' if halo else ''
    put(f'<text x="{n(x)}" y="{n(y)}" font-size="{sz}" text-anchor="{a}" font-weight="{700 if b else 400}" fill="{c}"{p}>{escape(t)}</text>')
def head(x,y,letter,t):
    txt(x,y,letter,11,I,True)
    txt(x+13,y-.45,t,8.9,I,True)
def group(name='',tr=''):
    put('<g'+(f' id="{name}"' if name else '')+(f' transform="{tr}"' if tr else '')+'>')
def close():put('</g>')
def rad(x,y,r,a): return (x+r*cos(radians(a)),y+r*sin(radians(a)))
def arr(a,b,c=I,w=1.8,l=6,both=False):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=hypot(dx,dy); u,v=dx/L,dy/L
    def tip(p,sg):
        q=(p[0]-sg*l*u,p[1]-sg*l*v)
        poly([p,(q[0]+v*l*.41,q[1]-u*l*.41),(q[0]-v*l*.41,q[1]+u*l*.41)],c)
    line((a[0]+(l*.8*u if both else 0),a[1]+(l*.8*v if both else 0)),(b[0]-l*.8*u,b[1]-l*.8*v),c,w)
    tip(b,1)
    if both:tip(a,-1)
def walk(x,y,h,phase=0):
    """Profile pose with an articulated shoulder, knee, ankle and layered garment."""
    z=h/100
    group(tr=f'translate({n(x)} {n(y)}) scale({n(z)})')
    skin,lo='#CF8F66','#A96B4B'
    def arm(s,near):
        a=(-2,-75); b=(-2+12*s,-58+4*abs(s))
        p=(b[0]+7,b[1]+15) if s>0 else (b[0]-8,b[1]+12)
        for colour,width in [(I,8.5),(('#0A8179' if near else '#005D61'),6.9)]:line(a,b,colour,width)
        for colour,width in [(I,6.3),((skin if near else lo),5.)]:line(b,p,colour,width)
        if near:line((p[0]-2,p[1]-3),(p[0]+2,p[1]-4),I,2.2)
        ellipse(p[0],p[1]+1,2.4,3.6,skin,I,.6)
    def leg(mode,near):
        a=(-4,-47)
        knees=[(11,-28),(-11,-25),(-4,-24),(12,-30)]
        ankles=[(20,-6),(-24,-9),(-5,-6),(-12,-14)]
        b,p=knees[mode],ankles[mode]
        c='#294E63' if near else '#102F47'
        line(a,b,I,13);line(b,p,I,8.3)
        line(a,b,c,11.5);line(b,p,c,7.1)
        line((b[0],b[1]),(p[0],p[1]),'#244459' if near else '#102F47',5.9)
        poly([(b[0]-4.9,b[1]-1),(b[0]+4.9,b[1]-2),(p[0]+3.4,p[1]),(p[0]-3.4,p[1])],c)
        if near:line((a[0]-1,a[1]),(b[0]-2,b[1]),'#577385',1.4)
        group(tr=f'translate({p[0]} {p[1]}) rotate({[-10,35,0,24][mode]})')
        box(-3,-1.5,6,4.2,'#C3D3D7',I,.7)
        path('M-3.8 1 L2 .4 Q4.7 2.7 9.3 3.8 Q11.4 4.2 10.7 6.2 L-4.8 6.2Z',I,I,.7)
        line((-4,5.4),(10.1,5.4),WH,1.8);line((2,1.5),(5.7,3.6),'#6AA4B8',1.2);close()
    leg([0,2,1,3][phase],False)
    leg([1,3,0,2][phase],True)
    arm([-1,-.3,1,.3][phase],False)
    path('M-12 -52 Q-12 -62 -10 -75 Q-9 -82 -3 -83 L4 -82 Q10 -77 9 -70 Q7 -58 7 -46 Q-1 -43 -14 -46Z','url(#jacket)',I,1.25)
    path('M-10 -68 Q-4 -57 -2 -54 L-9 -54 L2 -48 L-12 -48Z','#006163')
    path('M-2 -84 L-2 -88 L5 -89 L5 -82 Q2 -77 -4 -81Z',lo,I,.8)
    path('M-4 -89 Q-5 -98 2 -99 Q10 -100 10 -93 L12 -89 L10 -88 L9 -84 Q8 -82 2 -84 L0 -87Z',skin,I,.85)
    path('M-4 -87 Q-9 -95 -4 -99 Q1 -103 7 -100 L11 -99 Q11 -96 9 -95 L4 -95 L3 -91 L1 -91 L1 -88Z',I)
    circle(1,-90,1.65,skin);circle(8.3,-91.6,.75,I)
    path('M-10 -77 L-5 -84 Q2 -80 5 -81 L6 -77 Q-1 -79 -7 -74Z','#51C7B4',I,.8)
    path('M-18 -70 Q-18 -80 -10 -78 L-6 -73 L-8 -54 L-17 -56 Q-21 -60 -18 -70Z','#3E6276',I,1.25)
    path('M-17 -64 L-10 -63 L-11 -56 L-18 -58Z',I)
    path('M-13 -76 Q1 -87 3 -73 L5 -62 Q4 -59 -7 -62','none',I,2.9)
    line((-16,-72),(-16,-67),'#9AB0B8',1.45)
    arm([1,.3,-1,-.3][phase],True)
    close()


def person(art,x,y,h,c,k=0):
    e.clear()
    walk(x,y,h,k)
    block=''.join(e).replace('url(#jacket)',c).replace('#0A8179',c).replace('#006163',ink_tone(c,.32,I)).replace('#005D61',ink_tone(c,.23,I)).replace('#51C7B4',ink_tone(c,.52,WH))
    art.a('<g stroke-linejoin="round" stroke-linecap="round">'+block+'</g>')
from ink import tint as ink_tone
