"""Fig. 3. Between-time and cross-camera comparisons from archived tables.

All geometry in panel b for the two actual paths uses the same rigid motion
and tilt. No camera-dependent alignment. Poses, cameras and panel c are
illustrations. The inset in a uses the exact sampling schedule but a schematic
position coordinate for displaying a linear fit. Rebuild with Python 3 and Inkscape using the adjacent ink.py.
"""
from ink import Paper, data, I, B, O, T, V, G, M, P, W, H, Y as amber, fmt, tint
from html import escape
from math import cos, sin, radians, sqrt, hypot
p=Paper(3,1138,'Comparing position and motion on the same forecasts across times and views')
tracks=data("Fig3b_")
contrasts=data("Fig3d_")
group_rows=data("group_means")
assert len(tracks)==13 and len(contrasts)==8
# Compare the two views on the very same issued paths. The historical tables
# give D24 minus minimum jerk, the opposite of the contrast plotted here.
import csv
from pathlib import Path
archive=Path(__file__).resolve().parents[1]/"records"/"results"
def table(name):
    folder = archive if name == "choices.csv" else Path(__file__).resolve().parent/"data"
    with (folder/name).open(encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f) if r["domain"]=="spain"]
methods=table("choices.csv")
assert len(methods)==2 and all(r["lock"]=="Bjerk" and r["best"]=="D24" for r in methods)
views=table("terrace_intervals.csv")
def bounds(key,metric):
    if key!="same":
        r=next(z for z in contrasts if z['setting']==key and z['metric']==metric)
        a,b,m=(float(r[f]) for f in ('simlo','simhi','jerk_minus_D24'))
        assert a<m<b and abs(float(r['minimum_jerk'])-float(r['D24'])-m)<1e-10
        if key=="Spain_groups": return a,b,m
    view="same" if key=="same" else "opposite"
    row=next(z for z in views if z['view']==view and z['contrast']=='best_minus_lock_'+metric)
    vals=tuple(-float(row[k]) for k in ('simhi','simlo','estimate'))
    if key!="same": assert all(abs(x-y)<1e-8 for x,y in zip((a,b,m),vals))
    assert vals[0]<vals[2]<vals[1]
    return vals
put=p.a
WH=W
# Fine-scale vector components for the person and sensing apparatus.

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
put('<defs>')
def grad(id,stops,x2=0,y2=1):
    put(f'<linearGradient id="{id}" x1="0" y1="0" x2="{x2}" y2="{y2}">')
    for a,c in stops: put(f'<stop offset="{a}" stop-color="{c}"/>')
    put('</linearGradient>')
grad('steel',[(0,'#567689'),(.19,'#B8CCD5'),(.36,WH),(.67,'#CFDCE1'),(.98,'#5B788A')],1,0)
grad('barrel',[(0,I),(.21,'#809BAD'),(.36,'#305168'),(.8,'#102436'),(1,'#496679')])
grad('jacket',[(0,'#1AB09B'),(.7,T),(1,'#006D6B')],.2,1)
grad('dial',[(0,'#F8FBFD'),(.5,'#F1F6F8'),(1,WH)])
for k,c in [('A',I),('B',T)]:
    put(f'<linearGradient id="cone{k}" x1="{0 if k=="A" else 1}" y1="0" x2="{1 if k=="A" else 0}" y2="1"><stop offset="0" stop-color="{c}" stop-opacity=".23"/><stop offset="1" stop-color="{c}" stop-opacity=".025"/></linearGradient>')
put('</defs>')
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

def stopwatch(cx,cy):
    group('stopwatch',f'translate({cx} {cy})')
    ellipse(1,2,31.8,31.8,I,op=.12)
    for a in (-43,42):
        group(tr=f'rotate({a})')
        box(-2.35,-36,4.7,7,'url(#steel)',I,.7)
        box(-3.8,-37,7.6,3.6,I,I,.6,.8)
        line((-2.4,-36.3),(2.1,-36.3),'#9FB4BF',.7)
        close()
    box(-2.9,-35.5,5.8,6,'url(#steel)',I,.7)
    box(-5.8,-40,11.6,5.6,'url(#steel)',I,.75,1)
    for i in range(-4,5):line((i,-39.3),(i,-35.5),M,.33)
    circle(0,0,31.6,'url(#steel)',I,1)
    circle(0,0,29.6,I,WH,.5)
    circle(0,0,27.8,'url(#dial)',I,.6)
    for j in range(4):
        a=90*j-90
        path('M'+xy(rad(0,0,24.6,a+2))+' A24.6 24.6 0 0 1 '+xy(rad(0,0,24.6,a+88)),'none',T if j%2==0 else '#A4D9D2',3.8)
    for i in range(72):
        a=i*5
        line(rad(0,0,26.1,a),rad(0,0,21.2 if i%6==0 else 24.3,a),I,.7 if i%6==0 else .32)
    txt(0,14,'4.8 s',9.7,I,True,'middle')
    arr((0,0),(0,-20.2),O,1.6,4.2)
    line((0,0),(0,4.3),O,1.6)
    circle(0,0,2.8,I);circle(0,0,1.3,WH)
    close()

def camera(x,y,ybase,k):
    """Panning head on a bolted pedestal, vented weather housing and lens."""
    cc,sg=(I,1) if k=='A' else (T,-1)
    group('camera'+k,f'translate({x} {y}) scale({sg} 1)')
    h=ybase-y
    poly([(-10,h-1),(4,h-4),(38,h+1),(22,h+5)],I,op=.13)
    ellipse(0,h+1.2,10.5,4.2,I,I,.45)
    ellipse(0,h-.2,10.5,4.2,'#D6E4E9',I,.7)
    for a in [20,160,70,110]:
        xx,yy=rad(0,0,8.8,a)
        ellipse(xx,h+yy*.36,.75,.6,I)
    box(-4.8,h-5,9.6,5.4,'url(#steel)',I,.6)
    ellipse(0,h-5,4.8,1.7,M,I,.4)
    box(-3.1,19,6.2,h-23.6,'url(#steel)',I,.64)
    for j in (h-9,28):
        if j<21:continue
        box(-3.5,j,7,1.7,I)
        line((-1.9,j+.45),(.8,j+.45),G,.52)
    path('M-16 3 C-19 16 -14 25 -3 28','none',I,1.6)
    path('M-16 3 C-19 16 -14 25 -3 28','none','#557589',.6)
    box(-7.3,16,14.6,6.9,'url(#steel)',I,.85,.8)
    ellipse(0,16.5,7.4,2.45,I,I,.75)
    box(-4.8,6,9.6,11,I,I,.9,1.8)
    circle(0,11,5.5,M,I,.9);circle(0,11,3.6,G,I,.7)
    circle(0,11,1.35,I)
    group(tr='rotate(20)')
    poly([(-22,-6),(-14,-11),(14,-11),(19,-6),(19,5),(12,10),(-21,8)],'#CDDDE4',I,1)
    poly([(-22,-6),(-12,-11),(17,-11),(10,-5)],WH,I,.84)
    poly([(-22,-6),(10,-5),(10,10),(-22,9)],'#E3ECF0',I,.85)
    poly([(-22,6),(10,6.8),(10,10),(-22,9)],'#829EAE',I,.6)
    poly([(10,-5),(17,-11),(20,-7),(20,5),(10,10)],I,I,.8)
    for j in range(6):
        xx=-18+j*1.7
        line((xx,-2.2),(xx-.75,3.4),I,.78)
    box(-5,-.8,9,2.85,cc)
    for a in [(-20,5),(7,5.6),(-20,-3.8),(7,-3.2)]:circle(*a,.55,I)
    poly([(-23,-7),(-13,-12),(19,-12),(11,-6),(-23,-6.8)],WH,I,.7)
    line((-23,-6.3),(11,-5.45),cc,1.55)
    ellipse(15,.05,5.3,9.8,I,I,.7)
    box(15,-9.75,11,19.5,'url(#barrel)',I,.7)
    for u in (16,17.7,19.4,21.1,23.5):
        path(f'M{u} -9.45 C{u-4} -7 {u-4} 7 {u} 9.45','none','#92AEB9' if u<22 else cc,.7 if u<22 else 1.6)
    ellipse(26,0,5.8,10.1,'#6B8797',I,.8)
    ellipse(26.4,0,5.2,9.35,I,G,.52)
    ellipse(26.8,0,4.45,7.8,'#041828',cc,1.1)
    ellipse(27.1,0,3.05,5.65,'#1B5370','#9DDDE7',.48)
    ellipse(27.8,.6,2.1,4.1,'#061B31')
    ellipse(26.3,-2.4,1.1,1.85,WH)
    ellipse(28.7,2.95,.52,.87,'#A8ECF1')
    close()
    close()

# Viewing elevation arcsin(.61), ground scale 42.1 points/metre. Rotations about
# the vertical axis apply only to the drawing, never to the stored measurements.
C=(369,148); S=42.1; D=.61; ang=radians(16)
def ground(u,v):
    return C[0]+S*u,C[1]+S*D*v
def tile(u,v):
    return ground(u*cos(ang)-v*sin(ang),u*sin(ang)+v*cos(ang))
def position(row,k):
    x=float(row[k+'x'])-float(tracks[0]['Ax'])
    y=float(row[k+'y'])-float(tracks[0]['Ay'])
    cs=.45; sn=sqrt(1-cs**2)
    return 292+S*(cs*x-sn*y),163-S*D*(sn*x+cs*y)
def platform():
    p=[tile(x,y) for x,y in [(-3,-2),(3,-2),(3,2),(-3,2)]]
    down=lambda v,z:(v[0],v[1]+z)
    for a,b,c in [(p[1],p[2],'#9DB6C2'),(p[2],p[3],'#CDDBE1')]:
        poly([a,b,down(b,4),down(a,4)],c,'#90AAB6',.5)
    poly(p,'#F4F8F9','#86A5B4',.65)
    for i in range(12):
        for j in range(8):
            xx=-3+i*.5; yy=-2+j*.5
            col=['#EBF1F4','#F5F9FA','#F7FAFB','#EFF5F7','#ECF3F6'][(11*i+7*j+i*j)%5]
            poly([tile(xx+a,yy+b) for a,b in [(0,0),(.5,0),(.5,.5),(0,.5)]],col,'#BFCDD5',.36)
        v=tile(-3+i*.5,2)
        line(v,down(v,3.75),'#A6BCC6',.45)
    for j in range(8):
        v=tile(3,-2+j*.5)
        line(v,down(v,3.75),'#6D8996',.42)
    # Balustrade and shadow rotate with the paving blocks.
    a,b=tile(-3,-1.88),tile(3,-1.88)
    for z in [.14,.27,.4]:line(tile(-3,-1.88+z),tile(3,-1.88+z),'#D5E1E7',.9)
    for x in [-2.94,-1.96,-.98,0,.98,1.96,2.94]:
        aa=tile(x,-1.88)
        ellipse(*aa,2.45,1.2,'#9CB0BA')
        line(aa,down(aa,-20),'#6E8B9D',1.65)
        line((aa[0]-.28,aa[1]-.5),(aa[0]-.28,aa[1]-20),'#E7EFF3',.52)
    for z in [-7,-13,-20]:
        line(down(a,z),down(b,z),'#6B8695',1.8 if z==-20 else 1)
        line(down(a,z-.38),down(b,z-.38),'#DCE8ED',.66 if z==-20 else .37)

def cross(x,y,r,c=M):
    for j in [-1,1]: p.l(x-r,y+j*r,x+r,y-j*r,c,1.55 if r<3 else 1.95)
def timeline():
    p.h1(4,22,'a','Shared tracker, split times')
    p.t(451,22,'Spain, groups · 15 Hz',15.7,M,0,'r')
    # Four short walks correspond to equal fitting intervals.
    put('<g font-family="Liberation Sans" stroke-linejoin="round" stroke-linecap="round">')
    put('<g transform="translate(68 100) scale(1.57)">')
    stopwatch(0,0)
    close()
    xx=lambda j:141+307*j/4
    for k in range(4):
        s=xx(k+.5)
        ellipse(s+1,126,25,3.3,'#DEE8EF')
        walk(s,124,83 if k%2 else 81,k)
        p.t(s,149,'1.2 s',15.6,I,1,'m')
        p.l(xx(k)+3,143,s-24,143,H,1.6)
        p.l(s+24,143,xx(k+1)-3,143,H,1.6)
        p.l(xx(k)+3,139,xx(k)+3,147,H,1.6)
        p.l(xx(k+1)-3,139,xx(k+1)-3,147,H,1.6)
    close()
    X=lambda i:12+427*i/72
    p.box(X(18),186,X(36)-X(18),47,tint(amber,.84))
    for j in range(5):
        h=j in (1,2)
        p.l(X(j*18),185,X(j*18),235,tint(amber,.12) if h else H,1.15,'3 4')
        p.t(max(15,X(j*18)),180,('0' if not j else '%.1f'%(j*1.2))+' s',15.9,I if h else M,1,'m')
    p.l(X(0),200,X(72),200,I,1.9)
    for j in range(73):
        if j%6:
            p.dot(X(j),226,2.15,T)
        else:
            p.dot(X(j),200,5.3,I,W,1.4)
            cross(X(j),226,2.0)
    # The cut-out has 18 native sampling steps. The four grid times are omitted.
    left,right=35,262
    p.poly([(X(18),233),(X(36),233),(right,263),(left,263)],'none',0,'',tint(T,.916),True)
    p.l(X(18),233,X(36),233,T,2.1)
    p.l(X(18),233,left,263,tint(T,.49),1.3)
    p.l(X(36),233,right,263,tint(T,.49),1.3)
    p.t((left+right)/2,258,'Illustrative fit',15.5,T,1,'m')
    XX=lambda i:left+(right-left)*i/18
    # Deviations from the line sum to zero and have zero first moment.
    # This makes the shown line the actual least-squares fit of the illustrated dots.
    err=[3.4,6,2.8,-2,-4,-6.2,-2.6,5.2,-2.6,-6.2,-4,-2,2.8,6,3.4]
    err=[e-sum(err)/len(err) for e in err]
    grid=[i for i in range(19) if i%6]
    assert abs(sum(u*v for u,v in zip(grid,err))) < 1e-9
    Y=lambda i:311-2.37*i
    p.l(left,265,left,320,M,1.25)
    p.l(left,320,right,320,M,1.25)
    p.t(0,0,'Position',14.8,M,0,'m','transform="translate(17 293) rotate(-90)"')
    p.l(XX(0),Y(0),XX(18),Y(18),I,2.4)
    for i,e in zip(grid,err):
        p.l(XX(i),Y(i),XX(i),Y(i)+e,tint(T,.5),1.25)
        p.dot(XX(i),Y(i)+e,4.7,T,W,1.1)
    for i in range(0,19,6):cross(XX(i),320,3.8)
    p.t(left,344,'1.2 s',15.2,M,0,'m');p.t(right,344,'2.4 s',15.2,M,0,'m')
    p.t((left+right)/2,344,'Time',15.2,M,0,'m')
    for y,label,col in [(252,'0.4 s forecast grid',I),(282,'Grid times omitted',M),(312,'15 points per fit',T),(342,'Velocity from slope',I)]:
        x=294
        if y==282:cross(x,y-5,4.45)
        elif y==342:p.l(x-9,y,x+9,y-10,I,2.6)
        else:p.dot(x,y-5,5.0,col)
        p.t(x+17,y,label,15.25,col,y>=312)
def terrace():
    p.h1(478,22,'b','Two cameras, shared identities')
    p.t(1035,22,'EPFL Terrace   ·   A to B shown',15.0,M,0,'r')
    put('<g transform="translate(103 -13) scale(1.77 1.275)" font-family="Liberation Sans" stroke-linejoin="round" stroke-linecap="round">')
    platform()
    cam=[(250,52,127,'A'),(490,52,129,'B')]
    for x,y,h,k in cam:
        cc=I if k=='A' else T
        lens=(x+(26 if k=='A' else -26),y+9)
        aim=[(272,171),(470,184),(447,111)] if k=='A' else [(290,99),(272,171),(467,184)]
        poly([lens]+aim,'url(#cone'+k+')')
        for v in [aim[0],aim[2]]:line(lens,v,cc,.63,'2.5 2.6',.67)
    for x,y,h,k in cam:camera(x,y,h,k)
    # Fixed single transform on both series, with both start and end offsets visible.
    pts={k:[position(r,k) for r in tracks] for k in ('A','B')}
    ellipse(272,166,13.7,2.6,'#96B5C3',op=.45)
    group(tr='translate(271.5 165) scale(.80 1)')
    walk(0,0,58.5,0)
    close()
    poly(pts['A'],'none',W,3.4,closed=False)
    poly(pts['A'],'none',I,1.4,'3 1.4',closed=False)
    poly(pts['B'],'none',W,2.7,closed=False)
    poly(pts['B'],'none',T,1.1,'1.2 1.8',closed=False)
    for i in range(0,12,3):
        (x,y),(u,v)=pts['B'][i],pts['B'][i+3]
        if i==3:line((x,y),(u,v),tint(amber,.50),8.2)
        d=hypot(u-x,v-y)
        dest=(u-4*(u-x)/d,v-4*(v-y)/d)
        line((x,y),dest,W,3.55)
        arr((x,y),dest,T,2.1,6.4)
    for k,c in [('A',I),('B',T)]:
        for j,(u,v) in enumerate(pts[k]):
            if k=='A':circle(u,v,2.3,WH if j else c,c if j else WH,1.0)
            elif j%3==0:box(u-2.6,v-2.6,5.2,5.2,WH,c,1.34)
            else:circle(u,v,1.06,W,c,.68)
    x,y=384,192
    for j in range(4):box(x+j*S/4,y,S/4,2.6,I if j%2==0 else WH,I,.48)
    txt(x+S/2-10,y-4.5,'1 m horizontal',11.35,I,True,'middle',2.)
    close()
    # Distinguish real tracks, observed in both views, from the two schematic cameras.
    halo='stroke="white" stroke-width="4" paint-order="stroke"'
    p.t(759,136,'Paired measurements',15.7,I,1,'m',halo)
    p.poly([(732,140),(726,149)],I,1.35)
    p.poly([(789,140),(807,166)],T,1.5)
    p.t(705,210,'1.2 s displacement',15.7,T,1,'m',halo)
    p.poly([(705,193),(705,172)],T,1.6)
    # A's future record illustrates measurement differences. The eight input
    # positions are shown as timestamps only and end at the origin of time.
    for x,k,cc,lab in [(609,'A',I,'Input history'),(776,'B',T,'Motion reference')]:
        if k=='A':p.dot(x,44,5.5,W,cc,2.0)
        else:p.dot(x,44,5.7,W,cc,2.25,'s')
        p.t(x+13,49,'Camera '+k,17,cc,1)
        p.t(x+13,69,lab,15.55,M)
    ox=715
    def X(k):return ox+25.5*k
    ya,yb=295,319
    p.box(X(-7)-10,261,ox-X(-7)+10,66,'#EFF4F8')
    p.box(ox,261,X(12)-ox+11,66,tint(T,.955))
    p.box(X(3),286,X(6)-X(3),42,tint(amber,.84))
    p.t(625,279,'8 inputs from A',16.2,I,1,'m')
    p.t(869,279,'A after 0 s is for scoring only',15.85,I,1,'m')
    p.t(480,ya+5,'A',16.2,I,1)
    p.t(480,yb+5,'B',16.2,T,1)
    p.l(X(-7),ya,ox,ya,I,2.6)
    p.l(ox,ya,X(12),ya,I,1.85,'5 3')
    p.l(ox,260,ox,330,M,1.5,'3 3')
    for k in range(-7,13):
        p.dot(X(k),ya,4.75,I if k<=0 else W,W if k<=0 else I,1.3 if k<=0 else 1.7)
    p.t(700,yb+5,'Four 1.2 s secants',15.65,T,1,'r')
    for k in range(0,12,3):
        p.arr(X(k)+6,yb,X(k+3)-7,yb,T,2.8,10)
    for k in range(0,13,3):
        p.dot(X(k),yb,5.7,W,T,2.15,'s')
    for k in [-7,0,3,6,9,12]:
        p.t(X(k),347,('0' if k==0 else '%.1f'%(k*.4)).replace('-','−')+' s',15.45,I if k<=6 else M,k in (0,3,6),'m')
def motion():
    p.h1(4,389,'c','Four ways to compare forecasts')
    p.t(466,389,'Schematic',15.4,M,0,'r')
    for x,c,lab in [(514,I,'Reference'),(696,V,'Forecast'),(879,T,'Error')]:
        arr((x,383),(x+41,383),c,3.14,10.2,c==T)
        p.t(x+51,389,lab,16.3,c,1)
    for k,(label,caption) in enumerate([('Position','Distance at the same time'),('Speed','Difference in vector lengths'),('Turn','Difference in heading changes'),('Velocity vector','Distance between tips')]):
        x=8+262*k
        p.t(x,421,label,17.6,I,1)
        p.t(x,443,caption,15.6,M)
        if k>0:p.l(x-14,413,x-14,557,G,1.0)
    # Positions sampled at common times. The interior example is magnified in green.
    for i in range(6):
        x=22+41*i
        y1=548-83*sin(i*3.14159/7)
        y2=548+5*sin(i*3.14159/4)-3*i
        if i!=0:
            p.l(x,y1,x,y2,tint(T,.61),2,'4 4')
            p.l(x-41,last[0],x,y1,I,3.55)
            p.l(x-41,last[1],x,y2,V,3.55)
        if i==3:arr((x,y1+8),(x,y2-8),T,3.4,11,True)
        last=(y1,y2)
    for i in range(6):
        x=22+41*i
        y1=548-83*sin(i*3.14159/7)
        y2=548+5*sin(i*3.14159/4)-3*i
        if i==3:
            for y,c in ((y1,I),(y2,V)):p.dot(x,y,9.4,W,c,1.45)
        p.dot(x,y2,6.05,V,W,1.25)
        p.dot(x,y1,6.05,I,W,1.25)
    # Reference and forecast share the incoming direction in this illustration.
    A,F=126,193
    alpha,beta=-40,-9
    x=285
    for y,r,col in [(474,A,I),(542,F,V)]:
        for j in range(14,218,14):
            line((x+j,y-4.3),(x+j,y+4.3),H,.81)
        line((x,y),(x+212,y),G,1.05)
        arr((x,y),(x+r,y),col,5,14.4)
        circle(x,y,5.0,col)
    for u in (x+A,x+F):
        line((u,468),(u,548),M,1.35,'4 4')
    line((x,481),(x,535),M,1.35,'4 4')
    poly([(x+A,500),(x+F,500),(x+F,516),(x+A,516)],'#DCF2ED')
    arr((x+A,508),(x+F,508),T,3.5,10.4,True)
    x,y=581,550
    ref=rad(x,y,A,alpha); pred=rad(x,y,F,beta)
    pts=[rad(x,y,74,a) for a in range(alpha,beta+1)]
    poly([(x,y)]+pts,'#C8EAE4')
    for a in range(-60,1,5):
        line(rad(x,y,78,a),rad(x,y,86 if a%10==0 else 82,a),'#88A8B5',1.24)
    for r,a,c in [(37,alpha,I),(108,beta,V)]:
        path('M'+xy(rad(x,y,r,a))+f' A{r} {r} 0 0 1 '+xy((x+r,y)),'none',c,2.)
    line((x,y),(x+192,y),M,1.33,'5 4')
    arr((x-47,y),(x-5,y),M,3.1,12)
    arr((x,y),ref,I,4.75,14.25)
    arr((x,y),pred,V,4.75,14.25)
    circle(x,y,5,I)
    poly(pts,'none',T,4.4,closed=False)
    x,y=808,550
    ref=rad(x,y,A,alpha); pred=rad(x,y,F,beta)
    poly([(x,y),ref,pred],'#F0F5F7')
    line((x,y),(x+195,y),G,1.6,'5 4')
    arr((x,y),ref,I,4.75,14.25)
    arr((x,y),pred,V,4.75,14.25)
    arr(ref,pred,T,3.4,11.4,True)
    circle(x,y,5,I)


def diagram(x,c,y=594):
    if c==B:p.dot(x,y,5.7 if y<820 else 6.8,B,W,1)
    else:p.dot(x,y,5.7 if y<820 else 6.45,W,O,2.5,'s')
def chart():
    p.h1(4,590,'d','Error differences')
    p.t(198,590,'Minimum jerk − D24',16.8,I)
    for x,c,label in [(459,O,'Lower with minimum jerk'),(690,B,'Lower with D24')]:
        diagram(x,c,584.6)
        p.t(x+14,590,label,15.6,c,1)
    p.ticks(830,584.5,866,584.5,I)
    p.t(876,590,'Simultaneous 95% CI',15.65,I)
    p.box(4,598,1031,24,P)
    p.t(12,615,'Spain',15.4,I,1)
    p.t(67,615,'Velocity fitted to 15 off-grid positions per 1.2 s interval',15.1,M)
    p.l(586,603,586,617,H,1.15)
    p.t(602,615,'Terrace',15.4,I,1)
    p.t(679,615,'Velocity from 1.2 s displacements in each view',15.1,M)
    labels=[('Spain, groups','4,320 windows','11 sessions'),('EPFL Terrace','Same camera'),('EPFL Terrace','Other camera')]
    yrows=[682,747,812]
    settings=['Spain_groups','same','Terrace']
    for y,info in zip(yrows,labels):
        if y!=yrows[0]:
            ident='A' if y==yrows[1] else 'B'
            p.t(5,y-5,info[0],16.55,I,1)
            p.t(5,y+16,info[1],15.5,M)
            # Counterpart of the open symbols in panel b. Both camera directions enter the results.
            cc=I if ident=='A' else T
            p.dot(123,y+10.3,6.1,W,cc,2.1,'o' if ident=='A' else 's')
            p.l(5,y-33,136,y-33,G,1.1)
        else:
            for i,t in enumerate(info):
                p.t(5,y-14+20*i,t,16.55 if i==0 else 15.5,M if i>0 else I,i==0)
    p.t(5,640,'Reference',16.25,I,1)
    p.t(5,858,'Same 528 windows',15.15,M)
    p.t(5,877,'Same 9 people',15.15,M)
    axes=[('ADE','Position (cm)',-32,3,[-30,-20,-10,0]),
          ('speed','Speed (cm/s)',-1.6,20,[0,5,10,15,20]),
          ('turn','Turn (°)',-.20,2.2,[0,.5,1,1.5,2]),
          ('velocity','Velocity vector (cm/s)',-1.3,15,[0,5,10,15])]
    for k,(metric,lab,lo,hi,ticks) in enumerate(axes):
        x0,width=162+k*221,191
        X=lambda v:x0+width*(v-lo)/(hi-lo)
        p.t(x0+width*.5,640,lab,16.35,I,1,'m')
        for t in ticks:
            xx=X(t)
            p.l(xx,648,xx,852,H if t!=0 else M,.75 if t!=0 else 1.5)
            p.l(xx,852,xx,858,M,1.25)
            p.t(xx,875,str(t).replace('-','−'),15.1,I if t==0 else M,t==0,'m')
        p.l(x0,852,x0+width,852,M,1.2)
        for key,y in zip(settings,yrows):
            a,b,m=bounds(key,metric)
            c=O if m<0 else B
            p.box(min(X(0),X(m)),y-4.3,abs(X(0)-X(m)),8.6,tint(c,.843))
            p.l(X(a),y,X(b),y,c,3.15)
            for xx in (X(a),X(b)):p.l(xx,y-7.65,xx,y+7.65,c,2.05)
            diagram(X(m),c,y)
            xc=max(x0+27,min(X(m),x0+width-27))
            p.box(xc-32,y-32,64,19.5,W)
            p.t(xc,y-15,fmt(m),17.2,c,1,'m')
            p.box(x0+width/2-72,y+11,144,22,W)
            p.t(x0+width/2,y+27,'['+fmt(a,2,False)+', '+fmt(b,2,False)+']',15.4,M,0,'m')
def signs():
    p.h1(4,862,'e','Lower position error and higher speed error with minimum jerk')
    p.t(1033,862,'Group means',15.6,M,0,'r')
    metrics=['ADE_cm','speed_cm_s','turn_deg','vector_cm_s']
    labels=['Position','Speed','Turn','Velocity vector']
    ys=[968,995,1031,1062]
    p.t(5,918,'Group',15.9,M,1)
    p.t(5,941,'Windows',15.6,M)
    for y,label in zip(ys,labels):p.t(5,y+6,label,16.6,I,1)
    # The two measures are paired within a group. Turn and vector errors
    # remain separately identifiable under the original sign convention.
    for j in (0,1):
        cols=[r for r in group_rows if int(r['view'])==j and r['decoder']=='D24']
        assert len(cols)==[11,9][j] and sum(int(r['windows']) for r in cols)==[4320,528][j]
        paired=[float(r[metrics[0]])<0<float(r[metrics[1]]) for r in cols]
        ng=sum(paired)
        assert ng==[10,9][j]
        x0=148 if not j else 646
        X=lambda i:x0+(40.9 if not j else 44.8)*i
        lab,mode=[('Spanish sessions','Fit at held-out times'),('Terrace identities','Other camera')][j]
        p.t(x0-12,893,f'{ng}/{len(cols)}',22,T,1)
        p.t(x0+(50 if not j else 28),892,lab,16.6,I,1)
        p.t(X(len(cols)-1)+15,892,mode,15.4,M,0,'r')
        p.l(x0-18,950,X(len(cols)-1)+18,950,G,1.15)
        p.l(x0-18,1014,X(len(cols)-1)+18,1014,G,1.15)
        for i,r in enumerate(cols):
            x=X(i)
            p.t(x,918,int(r['group'])+1,15.5,I,1,'m')
            p.t(x,941,r['windows'],15.1,M,0,'m')
            if paired[i]:
                p.box(x-14,954,28,55,tint(T,.9),tint(T,.63),.98,12)
                p.l(x,ys[0]+6,x,ys[1]-6,T,1.75)
            for k,m in enumerate(metrics):
                value=float(r[m]);assert value!=0
                diagram(x,B if value>0 else O,ys[k])
    p.l(602,875,602,1073,H,1.35)
    p.l(5,1014,114,1014,G,1.15)

# Keep all technical drawings as live vector paths in the final PDF.
timeline()
terrace()
p.l(464,3,464,349,G,1.4)
motion()
chart()
group(tr='translate(0 56)')
signs()
close()
for y in [360,568,889]:p.l(4,y,1036,y,H,1.35)
p.end()

