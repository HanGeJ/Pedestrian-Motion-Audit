"""Supplementary Fig. 1. Run with Python 3, Inkscape and Liberation Sans.

The path, coordinate and rounding sketches use illustrative geometry. All
quantitative plots use archival data. The four CSV files are in data/. The SVG contains editable text and the PDF embeds the fonts.
"""
from pathlib import Path
import csv, html, math, os, subprocess

HERE = Path(__file__).resolve().parent
WIDTH = 170*72/25.4*2  # two drawing units per typographic point
HEIGHT = 705
W = WIDTH
I,M,F,G = '#13334C','#476175','#8CA4B4','#D2DFE5'
B,O,T,V = '#1864AA','#D54E22','#00877B','#8053AB'
WHITE = '#FFFFFF'
C, R = 'middle', 'end'
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="170mm" height="{HEIGHT*170/W:.8f}mm" viewBox="0 0 {W:.5f} {HEIGHT}">',
       '<title>Describing and predicting a walk</title>',
       '<desc>Reconstructing measured walks, projecting fitted forecasts, comparing projection and direct training at the recorded endpoint and perturbing observations in Japanese group walks.</desc>',
       '<rect width="100%" height="100%" fill="white"/>']
add=svg.append

def group(name):
    add(f'<g id="{name}">')

def end():
    add('</g>')

def txt(x,y,s,size=14.5,colour=I,bold=False,anchor='start'):
    assert size>=14
    add(f'<text x="{x:.4f}" y="{y:.4f}" fill="{colour}" font-family="Liberation Sans, Arial, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{html.escape(s)}</text>')

def path(d,colour=I,stroke=1.6,fill='none',dash=None):
    add(f'<path d="{d}" fill="{fill}" stroke="{colour}" stroke-width="{stroke}" stroke-linejoin="round" stroke-linecap="round"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')

def line(points,colour=I,stroke=1.6,dash=None,fill='none',close=False):
    path('M'+' L'.join(f'{x:.4f},{y:.4f}' for x,y in points)+(' Z' if close else ''),colour,stroke,fill,dash)

def segment(x,y,xx,yy,colour=I,stroke=1.6,dash=None):
    line([(x,y),(xx,yy)],colour,stroke,dash)

def rect(x,y,w,h,fill=I):
    add(f'<rect x="{x:.4f}" y="{y:.4f}" width="{w:.4f}" height="{h:.4f}" fill="{fill}"/>')

def circ(x,y,r,fill=I,border='none',stroke=1.1):
    add(f'<circle cx="{x:.4f}" cy="{y:.4f}" r="{r}" fill="{fill}" stroke="{border}" stroke-width="{stroke}"/>')

def arrow(x,y,xx,yy,colour=I,stroke=1.8,head=7):
    angle=math.atan2(yy-y,xx-x)
    vx,vy=math.cos(angle)*head,math.sin(angle)*head
    segment(x,y,xx-.7*vx,yy-.7*vy,colour,stroke)
    line([(xx,yy),(xx-vx+.46*vy,yy-vy-.46*vx),(xx-vx-.46*vy,yy-vy+.46*vx)],'none',0,fill=colour,close=True)

def heading(x,y,letter,title):
    txt(x,y,letter,22,I,True)
    txt(x+26,y,title,17.8,I,True)

def target(x,y,r=5.5):
    circ(x,y,r,WHITE,I,1.8)
    circ(x,y,r*.48,I)

def num(v,sign=False):
    return (f'{v:+.2f}' if sign else f'{v:.2f}').replace('-','−')

def read(stem):
    with (HERE/'data'/('FigS1_'+stem+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

times=sorted(read('time4'),key=lambda r: float(r['seconds']))
widths=read('seed_width')
# Setting order in Supplementary Table 6. Each row in the drawing contains
# two groups of five settings. Seedwise intervals belong to the full
# 180-comparison family and are not refitted on this subset.
settings=('eth','hotel','univ','zara1','zara2','sdd','station','solo','spain','japan')
assert len(widths)==60
assert all(r['family']=='180' and r['d']=='6' for r in widths)
scores={}
for task in ('compress','train'):
    for ds in settings:
        rows=[r for r in widths if r['dataset']==ds and r['task']==task]
        assert sorted(r['seed'] for r in rows)==['42','43','44']
        for key in ('est','simhi'):
            scores[task,key,ds]=max(float(r[key]) for r in rows)
gains={r['kind']:r for r in read('highrate') if r['panel']=='native' and r['domain']=='japan'}
[control]=[d for d in read('history13') if d['panel']=='native' and d['domain']=='japan' and d['version']=='q20']
assert [float(row['seconds']) for row in times]==[2.4,4.8,6.,7.2,9.6]
for key in ('base','test','matched'):
    row=gains[key]
    assert (int(row['n']),int(row['groups']))==(3552,10)
    assert abs(float(row['G'])-float(control[key]))<1e-9
    assert abs(float(row['C'])-float(row['E'])-float(row['G']))<1e-9

def diamond(x,y,r,col):
    line([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],WHITE,1.2,fill=col,close=True)

def inner(x,y):
    return sum(i*j for i,j in zip(x,y))

def demo(forecast):
    # Examples of discrete polynomial projection. Project the vertical
    # residual only, as the abscissae in both sketches already lie on the chord.
    # Endpoint coordinates are retained. This is the q=2 or q=3 polynomial
    # subspace described in Supplementary Note 3, with illustrative input.
    u=[i/24 for i in range(25)]
    basis=[]
    for order in range(3):
        c=[z*(1-z)*(2*z-1)**order for z in u]
        for q in basis:
            dot=inner(q,c)
            c=[x-dot*y for x,y in zip(c,q)]
        norm=math.sqrt(inner(c,c))
        basis.append([x/norm for x in c])
    if forecast:
        y=[22*math.sin(2*math.pi*t)+8*math.sin(3*math.pi*t)+4*math.sin(9*math.pi*t) for t in u]
    else:
        y=[-28*math.sin(math.pi*t)-11*math.sin(3*math.pi*t)+6*math.sin(7*math.pi*t) for t in u]
    def project(q):return [sum(inner(y,v)*v[i] for v in basis[:q]) for i in range(len(u))]
    return u, y, project(2), project(3)

def schematic(x,forecast):
    u,y,p6,p8=demo(forecast)
    def pts(d):
        return [(x+11+235*t,(71-3*t if forecast else 95-11*t)+v) for t,v in zip(u,d)]
    original=pts(y)
    segment(*original[0],*original[-1],G,1.3,'4 4')
    if not forecast:
        for i in range(1,24):
            segment(*original[i],*pts(p6)[i],F,1.3)
    line(original,I,1.9)
    for xx,yy in original[1:-1]:circ(xx,yy,2.65,I,WHITE,.75)
    line(pts(p6),B if forecast else T,3.1)
    if forecast:line(pts(p8),T,2.6,'5 4')
    circ(*original[0],4.8,I,WHITE,1)
    target(*original[-1])
    xx=x+267
    def trace(y,colour,name,marker):
        segment(xx,y,xx+26,y,colour,2 if marker=='trace' else 2.9,'4 3' if marker=='p8' else None)
        if marker=='trace':
            for offset in [4,13,22]:circ(xx+offset,y,2.8,colour,WHITE,.7)
        if marker=='p6':circ(xx+13,y,4.4,WHITE,B,2.1)
        if marker=='p8':diamond(xx+13,y,6,T)
        txt(xx+35,y+5,name,14.5,colour,marker in ['p6','p8'])
    if forecast:
        trace(47,I,'Original forecast','trace')
        trace(71,B,'P6  (6 coordinates)','p6')
        trace(95,T,'P8  (8 coordinates)','p8')
    else:
        trace(47,I,'Recorded positions','trace')
        trace(71,T,'Reconstruction','fit')
        target(xx+13,95)
        txt(xx+35,100,'Fixed endpoint',14.5)

def panel_a():
    group('a-reconstruction')
    heading(4,21,'a','Reconstructing a recorded walk')
    schematic(0,False)
    txt(4,131,'Coordinates for ADE ≤ 10 cm in ≥ 90% of windows',15.4,I,True)
    tones=["#8DD6C9","#51B6A6","#229A8A","#007E74","#075A59"]
    settings=[('station','Eindhoven'),('solo','Spain, solo'),('spain','Spain, groups'),('japan','Japan, groups')]
    for i,(key,name) in enumerate(settings):
        group('width-'+key)
        xc=58+117*i
        txt(xc,159,name,14.4,I,True,C)
        base=298
        segment(xc-52,base,xc+52,base,F,1.1)
        for j,row in enumerate(times):
            h=int(row[key])
            assert 2<=h<=24 and h%2==0
            x=xc+(j-2)*21.7
            rect(x-7.7,base-6.95*h,15.4,h*6.95,tones[j])
            txt(x,base-h*6.95-6,str(h),14.8,I,True,C)
        end()
    txt(5,332,'Horizon (s)',14.8,M)
    for j,row in enumerate(times):
        x=108+76*j
        rect(x,320,13,13,tones[j])
        txt(x+20,332,f"{float(row['seconds']):.1f}",14.8,I)
    end()

def panel_b():
    group('b-projection')
    heading(499,21,'b','Projecting the original winning forecast')
    schematic(496,True)
    txt(500,131,'Median ADE change (%)',15.4,I,True)
    segment(807,126,838,126,O,1.7,'5 4')
    txt(848,131,'1% margin',14.5,O,True)
    yy=lambda v:267-v*37.2
    for n in (0,1,2,3):
        segment(529,yy(n),955,yy(n),O if n==1 else F if n==0 else G,1.5 if n in [0,1] else 1,'5 4' if n==1 else None)
        txt(518,yy(n)+5,str(n),14.5,M,False,R)
    for i,row in enumerate(times):
        x=572+85*i
        val6,val8=[float(row[f'lock{k}_ADEpct']) for k in [6,8]]
        segment(x,yy(val6),x,yy(val8),'#9CBBC7',4.3)
        circ(x,yy(val6),6.8,WHITE,B,2.4)
        diamond(x,yy(val8),5.9,T)
        rect(x-23,yy(val6)-23,46,14,WHITE)
        txt(x,yy(val6)-11,f'{val6:.3f}'.replace('-','−'),14.4,B,True,C)
        txt(x,288,f'{val8:.3f}'.replace('-','−'),14.4,T,True,C)
        txt(x,311,f"{float(row['seconds']):.1f}",14.5,M,False,C)
    txt(740,336,'Horizon (s)',14.8,M,False,C)
    end()

def panel_c():
    group('c-recorded-endpoint')
    heading(4,378,'c','Six coordinates at the recorded endpoint')
    txt(4,406,'Settings below each ADE margin relative to D24',15.4,I,True)
    txt(36,464,'Margin',14.6,M,True,C)
    for j,title in enumerate(['All three estimates','Upper 95% CI limits']):
        cx=165+203*j
        txt(cx,437,title,15.1,I,True,C)
        segment(cx-93,443,cx+93,443,G,1.15)
        txt(cx-47,464,'P6',15,B,True,C)
        txt(cx+47,464,'D6',15,O,True,C)
    for x in (65,266):
        segment(x,449,x,626,G,1.15)
    for i,margin in enumerate([0.5,1,2]):
        y=493+51*i
        if i==1:
            rect(4,y-23,470,46,'#F0F5F8')
        txt(35,y+5,f'{margin}%',15.6,I,True,C)
        for j,key in enumerate(['est','simhi']):
            for k,(task,colour) in enumerate([('compress',B),('train',O)]):
                cx=118+203*j+94*k
                good=[scores[task,key,ds]<margin for ds in settings]
                for n,flag in enumerate(good):
                    x=cx-18+(n%5-2)*11.6
                    yp=y+(-6 if n<5 else 6)
                    circ(x,yp,4.4,colour if flag else WHITE,
                         colour if flag else F,1.1 if flag else 1.5)
                txt(cx+26,y+6,str(sum(good)),17,colour,True,C)
    circ(12,643,4.6,I)
    txt(23,648,'Below margin',14.4,M)
    circ(144,643,4.4,WHITE,F,1.5)
    txt(155,648,'At or above margin',14.4,M)
    txt(469,648,'10 settings',14.4,M,False,R)
    txt(4,681,'P6 projects D24',14.7,B,True)
    txt(223,681,'D6 fits four path coefficients',14.7,O,True)
    end()

def rounding():
    # Native-rate history, illustrated at selected instants. All interior
    # observations are independently mapped to their closest grid point.
    x0,y0=502,398
    step=23.8
    loc=lambda u,v:(x0+u*step,y0+v*step)
    for i in range(10):
        segment(*loc(i,0),*loc(i,3),G,1.15)
    for i in range(4):
        segment(*loc(0,i),*loc(9,i),G,1.15)
    raw=[(.16,2.8),(1.22,2.38),(2.27,1.55),(3.28,.6),(4.36,.30),(5.35,.56),(6.25,1.39),(7.30,1.72),(8.02,1.58),(8.83,1.09)]
    pts=[loc(*p) for p in raw]
    line(pts,B,2.3)
    for x,y in raw[1:-1]:
        a,b=loc(x,y)
        u,v=loc(round(x),round(y))
        segment(a,b,u,v,O,1.4)
        circ(a,b,3.6,B,WHITE,1.1)
        rect(u-3.6,v-3.6,7.2,7.2,O)
    for p in [pts[0],pts[-1]]:circ(*p,5.5,I,WHITE,1.2)
    x=762
    circ(x,405,4.3,B)
    txt(x+14,410,'Native-rate position',14.4)
    rect(x-4,428,8,8,O)
    txt(x+14,437,'Rounded to 20 cm grid',14.4)
    circ(x,459,5.4,I)
    txt(x+14,464,'Fixed first and last',14.4)

def panel_d():
    group('d-history-perturbation')
    heading(499,378,'d','Rounding history in Japanese group walks')
    rounding()
    txt(500,499,'ADE of C − fitted ADE (cm)',15.4,I,True)
    segment(744,494,767,494,I,2.1)
    for xx in (744,767):segment(xx,489,xx,499,I,1.5)
    txt(777,499,'Simultaneous 95% CI',14.4)
    xx=lambda v:795+v*4.87
    for v in [-30,-20,-10,0,10,20,30]:
        segment(xx(v),516,xx(v),663,M if v==0 else G,1.5 if v==0 else 1)
        txt(xx(v),683,str(v).replace('-','−'),14.3,M,False,C)
    for i,(key,labels) in enumerate([('base',['Original history']),('test',['Rounded at','test only']),('matched',['Rounded in','training and test'])]):
        row=gains[key]
        y=543+53*i
        v,lo,hi=[float(row[k]) for k in ['G','simlo','simhi']]
        assert -33<lo<v<hi<33
        colour=B if v>0 else O
        for j,label in enumerate(labels):
            txt(500,y+5+(j-(len(labels)-1)/2)*18.7,label,14.7)
        segment(xx(lo),y,xx(hi),y,colour,3)
        for t in (lo,hi):segment(xx(t),y-6.6,xx(t),y+6.6,colour,1.8)
        circ(xx(v),y,6.4,colour,WHITE,1.4)
        rect(xx(v)-26,y-26,52,16,WHITE)
        txt(xx(v),y-12,num(v,True),15.3,colour,True,C)
    end()

if __name__=='__main__':
    segment(483,4,483,339,G,1.25)
    segment(483,365,483,691,G,1.25)
    segment(4,352,W-4,352,G,1.25)
    panel_a()
    panel_b()
    panel_c()
    panel_d()
    add('</svg>')
    out=HERE.parent/'fig'/'figS1.svg'
    out.write_text('\n'.join(svg),encoding='utf-8')
    subprocess.run(['inkscape',str(out),'--export-filename='+str(out.with_suffix('.pdf'))],check=True,env=dict(os.environ, SOURCE_DATE_EPOCH='1798329600', TZ='UTC'))
