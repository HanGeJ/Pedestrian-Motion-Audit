"""Supplementary Figure 4. Requires Inkscape and Liberation Sans.

SVG text remains editable, and the PDF embeds the two fonts. A is a three-rule
schematic, not a fitted trajectory. B uses the six paths in Supplementary Note 2,
with independent example parameters and the same unit chord. C and D read only
the unrounded archival values in Fig5_S4cd_Thirteen_rules.csv.
"""
from pathlib import Path
import csv, html, math, cmath, subprocess

HERE = Path(__file__).resolve().parent
WIDTH = 183*72/25.4*2  # two drawing units per typographic point
HEIGHT = 928
W = WIDTH
I,M,F,G = '#13334C','#476175','#8CA4B4','#D2DFE5'
B,O,T,V = '#1864AA','#D54E22','#00877B','#8053AB'
WHITE = '#FFFFFF'
RULES = ['#5076BA','#35AFA0','#E4AC50']
C, R = 'middle', 'end'
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="183mm" height="{HEIGHT*183/W:.8f}mm" viewBox="0 0 {W:.5f} {HEIGHT}">',
       '<title>Choosing a path at a recorded endpoint</title>',
       '<desc>Four schematic choices, six additional analytic motion rules, and mean displacement errors and simultaneous intervals for four settings.</desc>',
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

def eye(x,y,seen):
    col=T if seen else I
    path(f'M{x-12},{y} Q{x},{y-14} {x+12},{y} Q{x},{y+14} {x-12},{y} Z',col,1.8,WHITE)
    circ(x,y,4.4,col)
    circ(x+1.3,y-1.4,1.3,WHITE)
    if not seen:
        segment(x-9,y-9,x+9,y+9,WHITE,4.6)
        segment(x-9,y-9,x+9,y+9,col,2.1)

def heading(x,y,letter,title):
    txt(x,y,letter,22,I,True)
    txt(x+26,y,title,17.8,I,True)

def target(x,y,r=5.5):
    circ(x,y,r,WHITE,I,1.8)
    circ(x,y,r*.48,I)

def num(v,sign=False):
    return (f'{v:+.2f}' if sign else f'{v:.2f}').replace('-','−')

# Read recorded-endpoint comparisons. Never reconstruct differences by
# subtracting the rounded quantities displayed in C.
with (HERE/'data'/'Fig5_S4cd_Thirteen_rules.csv').open(encoding='utf-8-sig',newline='') as f:
    data=list(csv.DictReader(f))
assert [r['domain'] for r in data]==['station','solo','spain','japan']
for r in data:
    assert r['unit']=='cm'
    for key in ['H7','O13','H13','D24','Step13','Step13_minus_D24','simlo','simhi']:
        r[key]=float(r[key])
    assert math.isclose(r['Step13']-r['D24'],r['Step13_minus_D24'],abs_tol=1e-10)
    assert r['simlo']<=r['Step13_minus_D24']<=r['simhi']

def at(u):
    # All three illustrative candidates have the same along-chord progress.
    # A vertical interval is the convex hull at each time, so clamping the
    # vertical displacement gives the exact stepwise hindsight projection.
    f=math.sin(math.pi*u)
    g=math.sin(2*math.pi*u)
    base=168-19*u
    ys=[base+dy*f for dy in [-49,-5,43]]
    walk=base-5*f+g*(23+13*f)
    return ys,walk

def weights(k,u):
    if k<2: return [0,0,1] if k==0 else [0,1,0]
    ys,w=at(u)
    if u<=0 or u>=1: return [0,1,0]
    if k==2:
        delta=w-ys[1]
        a=max(0,min(1,-delta/(ys[1]-ys[0])))
        c=max(0,min(1,delta/(ys[2]-ys[1])))
        return [a,1-a-c,c]
    # Illustrative learned weights, generated independently of the test walk.
    logits=(-1.2+3.8*u,1.12,2.15-5.6*u)
    p=[math.exp(v) for v in logits]
    return [v/sum(p) for v in p]

def choice(k,u):
    return sum(v*p for v,p in zip(at(u)[0],weights(k,u)))

def panel_a():
    group('a-selection-and-information')
    heading(4,22,'a','Access to the test walk')
    # A separate legend distinguishes access to the interior from the common
    # knowledge of both anchors. The actual walk is shown even when hidden.
    segment(324,16,351,16,O,2.5,'5 4')
    txt(361,21,'Test walk',14.5)
    segment(456,16,484,16,I,3.1)
    circ(470,16,4,I,WHITE,1)
    txt(495,21,'Selected path',14.5)
    for i,col in enumerate(RULES):
        segment(623,10+6*i,645,10+6*i,col,3.2)
    txt(655,21,'Three example rules',14.5)
    target(873,16)
    txt(886,21,'Recorded endpoint',14.5)
    titles=['Validation choice','Whole-path hindsight','Stepwise hindsight','Step13 prediction']
    subs=['One rule per fold','One rule per walk','Mix using the test walk','Mix using history and endpoint']
    us=[t/12 for t in range(13)]
    # Verify that the depicted hindsight rule is indeed the whole-path winner.
    ade=[sum(abs(at(u)[0][j]-at(u)[1]) for u in us) for j in range(3)]
    assert ade.index(min(ade))==1
    for k in range(4):
        group('selector-'+str(k+1))
        left=k*W/4
        centre=left+W/8
        x0=left+50
        x=lambda u:x0+192*u
        eye(left+23,55,k in (1,2))
        txt(left+44,61,titles[k],17.1,I,True)
        txt(left+11,83,subs[k],14.6,M)
        # The three time-aligned candidates are always drawn, including when
        # the illustrated selector is not allowed to use the interior.
        for i,col in enumerate(RULES):
            line([(x(u),at(u)[0][i]) for u in us],col,2.6)
        if k>=2:
            for u in us[1:-1]:
                ys,w=at(u)
                segment(x(u),ys[0],x(u),ys[2],'#AEC3CE',1.15)
                for y,col in zip(ys,RULES): circ(x(u),y,2.5,col)
        else:
            for j in [3,6,9]:
                u=j/12
                segment(x(u),choice(k,u),x(u),at(u)[1],F,1.4,'2 3')
        # Short history of the same walk. The recorded position is common.
        hist=[(x0-41,154),(x0-27,156),(x0-13,161),(x0,168)]
        line(hist,I,2.7)
        for hx,hy in hist[:-1]:circ(hx,hy,3.4,I,WHITE,1)
        points=[(x(u),choice(k,u)) for u in us]
        if k<2:line(points,RULES[2-k],6.8)
        line(points,I,3.3)
        line([(x(u),at(u)[1]) for u in us],WHITE,4.7,'4.6 4.8')
        line([(x(u),at(u)[1]) for u in us],O,2.6,'4.6 4.8')
        for px,py in points[1:-1]:
            circ(px,py,3.6,I,WHITE,1)
        circ(x(0),168,5.2,I,WHITE,1.35)
        target(x(1),149,6.1)
        for j,u in enumerate(us[1:-1],1):
            y=218
            probs=weights(k,u)
            assert math.isclose(sum(probs),1) and min(probs)>-1e-9
            for p,col in zip(probs,RULES):
                if p>1e-8:rect(x(u)-6.5,y,13,p*31,col)
                y+=p*31
        txt(x0+3,238,'Weights',14.2,M,False,R)
        for t in [1,6,11]:txt(x(t/12),266,str(t),14.1,M,False,C)
        txt(x0+3,266,'Step',14.1,M,False,R)
        end()
    end()

def arc(u,phi):
    return math.sin(u*phi)/math.sin(phi)*cmath.exp(1j*(u-1)*phi)

def turn(u):
    # The geometric sum equals the cumulative rotation in Supplementary
    # Note 2 at each integer step. Its continuation only guides the eye.
    v=.11*cmath.exp(-1.6j)
    omega=.28
    return v*cmath.exp(1j*omega)*(1-cmath.exp(12j*omega*u))/(1-cmath.exp(1j*omega))

def hermite(u,mirror):
    a=complex(-.38,-1.10) if mirror else complex(.57,-1.83)
    b=a.conjugate() if mirror else 0j
    return (3-2*u)*u*u+u*(1-u)*((1-u)*a-u*b)

def example(j,u):
    f=u*(1-u)
    if j==0:return arc(u,1.2)
    if j==1:return turn(u)+u*u*(1-turn(1))
    if j==2:return complex(u-.64*f,0)
    if j==3:return arc(u+.73*f,1.2)
    return hermite(u,j==5)

def panel_b():
    group('b-analytic-rule-examples')
    segment(5,283,W-5,283,G,1.2)
    heading(4,310,'b','Six additional paths')
    segment(277,305,306,305,T,2.7)
    for i in [0,1,2]:circ(277+14.5*i,305,3.5,T,WHITE,1)
    txt(315,310,'Equal time intervals',14.5)
    arrow(502,305,529,305)
    txt(539,310,'Direction of travel',14.5)
    for i,h in enumerate([5,9,13,17]):rect(739+6*i,312-h,4.4,h,T)
    txt(774,310,'Distance per step, common scale',14.5)
    names=['Circular arc','Corrected turn','Variable line','Variable arc','Stop','Mirror']
    for i,name in enumerate(names):
        group('rule-'+str(i+1))
        xc=(i+.5)*W/6
        txt(xc,344,name,16,I,True,C)
        length=122
        base=411 if i!=2 else 393
        def pt(z):return xc-length/2+z.real*length,base+z.imag*length
        if i!=2:segment(*pt(0j),*pt(1+0j),G,1.3,'4 4')
        if i==1:
            line([pt(turn(j/72)) for j in range(73)],F,1.8,'4 3')
            circ(*pt(turn(1)),3.1,WHITE,F,1.4)
            # Show where the uncorrected turn would have landed.
            arrow(*pt(turn(1)+.10*(1-turn(1))),*pt(turn(1)+.86*(1-turn(1))),O,1.7,6.2)
        curve=[example(i,u/144) for u in range(145)]
        assert abs(curve[0])<1e-9 and abs(curve[-1]-1)<1e-9
        line([pt(z) for z in curve],T,3.1)
        for j in range(2,12,2):circ(*pt(example(i,j/12)),4.3,T,WHITE,1.15)
        v=curve[1]-curve[0]
        v/=abs(v)
        arrow(*pt(-.188*v),*pt(-.061*v),I,2,6.3)
        v=curve[-1]-curve[-2]
        v/=abs(v)
        if i!=4:
            arrow(*pt(1+.063*v),*pt(1+.191*v),I,2,6.3)
        else:
            # The analytic derivative is zero at the end of the Stop cubic.
            for xx in (xc+72,xc+77):rect(xx,base-5.4,3.1,10.8,I)
        circ(*pt(0j),4.5,I,WHITE,1.1)
        target(*pt(1+0j),4.9)
        increments=[abs(example(i,(j+1)/12)-example(i,j/12)) for j in range(12)]
        for j,d in enumerate(increments):
            h=168*d
            rect(xc-62+j*10.5,487-h,8.4,h,T)
        segment(xc-63,487.5,xc+63,487.5,G,1)
        end()
    end()

def panel_c():
    group('c-absolute-mean-ADE')
    segment(5,505,W-5,505,G,1.2)
    heading(4,534,'c','Mean ADE at recorded endpoints (cm)')
    methods=[('H7','Mix of 7',O),('O13','One of 13',V),('H13','Mix of 13',T),('D24','D24',B),('Step13','Step13',I)]
    for x,(_,name,col) in zip([389,511,651,790,901],methods):
        rect(x,521,14,14,col)
        txt(x+21,534,name,15.2,col,True)
    start=44
    width=(W-start-1)/4
    base=774
    yy=lambda v:base-3.42*v
    for tick in range(0,51,10):
        segment(start-8,yy(tick),W-5,yy(tick),F if tick==0 else G,1.2 if tick==0 else 1)
        txt(start-17,yy(tick)+4.6,str(tick),14.3,M,False,R)
    names=['Eindhoven','Spain, solo','Spain, groups','Japan, groups']
    for idx,row in enumerate(data):
        group('setting-'+row['domain'])
        xc=start+(idx+.5)*width
        txt(xc,562,names[idx],16.4,I,True,C)
        txt(xc,581,'n = '+format(int(row['N']),','),14.4,M,False,C)
        for dx,(key,name,col) in zip([-87,-46,-5,45,86],methods):
            x=xc+dx
            v=row[key]
            assert 0<v<50
            rect(x-15.3,yy(v),30.6,base-yy(v),col)
            if any(yy(v)-18.3 <= yy(tick) <= yy(v)-5.5 for tick in range(10,51,10)):
                rect(x-19.7,yy(v)-18.4,39.4,13.1,WHITE)
            txt(x,yy(v)-7,num(v),14.3,col,True,C)
        end()
    end()

def panel_d():
    group('d-contrast-and-intervals')
    heading(4,810,'d','Step13 − D24 (cm)')
    segment(351,804,392,804,I,2.3)
    for xx in (351,392):segment(xx,799,xx,809,I,1.7)
    circ(371.5,804,5.2,I,WHITE,1.2)
    txt(403,810,'Simultaneous 95% CI',14.6)
    txt(W-44,810,'Lower ADE for D24',14.6,B,True,R)
    arrow(W-33,805,W-6,805,B,2,7)
    start=44
    width=(W-start-1)/4
    for idx,row in enumerate(data):
        group('interval-'+row['domain'])
        xc=start+(idx+.5)*width
        xx=lambda t:xc+(t-2.75)*29.6
        val,lo,hi=[row[k] for k in ('Step13_minus_D24','simlo','simhi')]
        point=num(val,True)+' ['+num(lo)+', '+num(hi)+']'
        txt(xc,841,point,15.6,I,True,C)
        for tick in (0,2,4,6):
            segment(xx(tick),854,xx(tick),890,M if tick==0 else G,1.5 if tick==0 else 1.15)
            txt(xx(tick),909,str(tick),14.3,M,False,C)
        segment(xx(-.7),890,xx(6.6),890,F,1)
        segment(xx(lo),872,xx(hi),872,I,3.1)
        for v in (lo,hi): segment(xx(v),865.5,xx(v),878.5,I,1.9)
        if hi-lo>.5:
            circ(xx(val),872,6,I,WHITE,1.5)
        else:
            # Keep both caps visible in the unusually narrow station interval.
            circ(xx(val),872,1.72,I,WHITE,.7)
        end()
    end()

if __name__=='__main__':
    panel_a()
    panel_b()
    panel_c()
    panel_d()
    add('</svg>')
    out=HERE.parent/'fig'/'figS4.svg'
    out.write_text('\n'.join(svg),encoding='utf-8')
    subprocess.run(['inkscape',str(out),'--export-filename='+str(out.with_suffix('.pdf'))],check=True)
