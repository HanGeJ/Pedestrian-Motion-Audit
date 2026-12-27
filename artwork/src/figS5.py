"""Rebuild Supplementary Figure 5 from the two CSV files in data/.

Requires Inkscape and Liberation Sans.
All coordinates are in PostScript points. The paths connect measured samples
or the supplied completion samples, without interpolation or smoothing.
"""
from pathlib import Path
from math import sin, cos, radians, dist, isclose
from collections import defaultdict
from html import escape
import csv
import subprocess

ROOT = Path(__file__).resolve().parent
W, H = 183*72/25.4, 457
DARK, BLUE, RED = '#13334C', '#1864AA', '#D54E22'
TEAL, VIOLET = '#00877B', '#8053AB'
MUTED, FAINT, GRID, WHITE = '#485F70', '#8AA5B5', '#CDDDE3', '#FFFFFF'
REC, A, B, D, HIST = 'recorded', 'chord', 'minimum_acceleration', 'D24', 'history'
COL = {REC:DARK, A:VIOLET, B:RED, D:BLUE, HIST:TEAL}
DASH = {A:'3 2', B:'', D:'', REC:'', HIST:''}
names = {'eth':'ETH', 'hotel':'Hotel', 'univ':'Univ', 'zara1':'Zara 1',
         'zara2':'Zara 2', 'station':'Eindhoven', 'solo':'Spain, solo',
         'spain':'Spain, groups', 'japan':'Japan, groups', 'sdd':'SDD'}

def rows(file):
    with (ROOT/'data'/file).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

walks = defaultdict(lambda:defaultdict(dict))
for r in rows('Fig5_S5ab_Two_walks.csv'):
    walks[r['window']][r['path']][int(r['step'])] = float(r['x_m']), float(r['y_m'])
results = {d['domain']:d for d in rows('FigS5c_Recorded_endpoint.csv')}
assert set(names)==set(results)
assert sum(int(r['N']) for r in results.values())==103813
for d in walks.values():
    for k in (REC, A, B, D):
        assert set(d[k])==set(range(13))
        for i in (0,12):
            assert dist(d[k][i],d[REC][i])<1.e-6
for d in results.values():
    assert isclose(float(d['R'])-float(d['D24']),float(d['R_minus_D24']),abs_tol=1.e-8)

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="183mm" height="{H*25.4/72:.9f}mm" viewBox="0 0 {W:.9f} {H}">',
       '<title>Position errors from three completions at recorded endpoints</title>',
       '<desc>Two recorded walks, distances from the walker at each step, '
       'and paired comparisons of the selected rule with D24 in ten settings.</desc>']
add = svg.append

def group(id_):
    add(f'<g id="{id_}">')

def close():
    add('</g>')

def text(x,y,s,c=DARK,fs=7.6,bold=False,anchor='start',rotate=0):
    tr=f' transform="rotate({rotate} {x} {y})"' if rotate else ''
    add(f'<text x="{x:.4f}" y="{y:.4f}" fill="{c}" font-family="Liberation Sans, Arial, sans-serif" font-size="{fs}" font-weight="{700 if bold else 400}" text-anchor="{anchor}"{tr}>{escape(str(s))}</text>')

def line(p,c=DARK,lw=1,fill='none',dash='',closed=False):
    path='M'+' L'.join(f'{x:.4f} {y:.4f}' for x,y in p)+(' Z' if closed else '')
    ds=f' stroke-dasharray="{dash}"' if dash else ''
    add(f'<path d="{path}" stroke="{c}" stroke-width="{lw}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round"{ds}/>')

def seg(x,y,u,v,c=DARK,lw=1,dash=''):
    line([(x,y),(u,v)],c,lw,dash=dash)

def rect(x,y,w,h,color):
    add(f'<rect x="{x:.4f}" y="{y:.4f}" width="{w:.4f}" height="{h:.4f}" fill="{color}"/>')

def circle(x,y,r,c,edge='none',lw=0):
    add(f'<circle cx="{x:.4f}" cy="{y:.4f}" r="{r:.4f}" stroke="{edge}" stroke-width="{lw}" fill="{c}"/>')

def mark(x,y,key,r=2.45,edge=WHITE,lw=.6):
    color=COL[key]
    if key in (REC,HIST):
        circle(x,y,r,color,edge,lw)
        return
    vertices = {B:[(-.9,-.9),(.9,-.9),(.9,.9),(-.9,.9)],
                A:[(0,-1.23),(1.14,.9),(-1.14,.9)],
                D:[(-1.23,0),(0,-1.23),(1.23,0),(0,1.23)]}[key]
    line([(x+u*r,y+v*r) for u,v in vertices],edge,lw,color,closed=True)

def header(x,y,lbl,title):
    text(x,y,lbl,DARK,11,True)
    text(x+13,y,title,DARK,8.8,True)

def walker(x,y):
    # A human pictogram identifies the forecast origin. Its feet straddle step 0.
    add(f'<g transform="translate({x} {y}) scale(.94)">')
    circle(1.8,-18,2.1,DARK)
    add(f'<path fill="{DARK}" d="M-1.7,-14.8 C-.4,-15.7 1.9,-15.7 2.3,-14.1 L3.6,-11.4 6.6,-9.8 Q7.8,-8 5.8,-8.2 L2.6,-9.8 1.1,-11.3 .2,-7.7 2.5,-5.5 4.4,-1.6 Q4.8,.2 2.9,-.2 L.5,-4 -2.7,-6.7 Q-3.4,-7.5 -3,-9.5 L-2.3,-12.4 -4.5,-10.7 -5.2,-7.8 Q-6.5,-6.4 -6.9,-8.3 L-6.2,-11.8 Z M-3.3,-7.4 -1.3,-5.7 -2.4,-3.8 -6.4,-.5 Q-8.1,.1 -8,-1.7 L-4.5,-5.3 Z"/>')
    close()

def goal(x,y):
    circle(x,y,4,WHITE,DARK,1.25)
    circle(x,y,1.8,DARK)
    seg(x,y-4,x,y-17,DARK,1.15)
    line([(x,y-17),(x+9.1,y-14.3),(x,y-11.6)],DARK,.55,DARK,closed=True)

def scale(x,y):
    seg(x,y,x+S,y,DARK,1.15)
    for u in (x,x+S):
        seg(u,y-2.7,u,y+2.7,DARK,1)
    text(x+S+5,y+2.6,'1 m',DARK,7.4)

def intervals(q):
    return {k:[100*dist(q[k][i],q[REC][i]) for i in range(13)] for k in (A,B,D)}

S=30.0
Z=1.5
def project(d,angle,x,y):
    c,s=cos(radians(angle)),sin(radians(angle))
    ox,oy=d[REC][0]
    def project_point(p):
        u,v=p[0]-ox,p[1]-oy
        return x+S*(c*u-s*v), y-S*(s*u+c*v)
    return {k:{i:project_point(p) for i,p in path.items()} for k,path in d.items()}

def zoom(q,errors,right):
    cx,cy,r=(373,61,47.0) if right else (207,119,45.0)
    a,b=q[A][5],q[REC if right else D][5]
    mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
    p={k:(cx+Z*(q[k][5][0]-mx),cy-(4 if right else 0)+Z*(q[k][5][1]-my)) for k in (A,B,REC,D)}
    # The step-5 inset is a uniform magnification around a translated midpoint.
    for key in (A,B,D):
        assert isclose(dist(p[REC],p[key]),S*Z*errors[key][5]/100,abs_tol=1.e-6)
    if right:
        line([(cx+19,cy+r-4),(401,113),(q[B][5][0]-3.5,q[B][5][1]-4.5)],FAINT,.7,dash='2 2')
    else:
        line([(q[A][5][0]+5,q[A][5][1]+3),(145,119),(cx-r+2,cy)],FAINT,.7,dash='2 2')
    circle(cx,cy,r,'#F5F9FB','#B3CDD7',.75)
    for k in (A,B,D):
        line([p[REC],p[k]],COL[k],1.3,dash=DASH[k])
    for k in (A,B,D,REC):
        mark(*p[k],k,3.1,WHITE,.8)
    if right:
        text(cx+5,cy-21,'Step 5',DARK,8,True)
        text(cx+5,cy-11,'Error (cm)',MUTED,7.1)
        pos={A:(7,-1,'start'),B:(-5,-5,'end'),D:(-4,10,'end')}
    else:
        text(cx+4,cy-7,'Step 5',DARK,8,True)
        text(cx+4,cy+3,'Error (cm)',MUTED,7.1)
        pos={A:(-6,2,'end'),B:(-5,3,'end'),D:(6,2,'start')}
    for key,(dx,dy,anchor) in pos.items():
        u,v=p[key]
        text(u+dx,v+dy,f'{errors[key][5]:.2f}',COL[key],7.3,True,anchor)

def spatial(window,right):
    d=walks[window]
    q=project(d,183,372,145) if right else project(d,7,18,151)
    errors=intervals(d)
    group('map-'+window)
    if right:
        header(274,10.8,'b','Spain, individual walk')
        line([q[HIST][i] for i in range(-7,1)],TEAL,1.1)
        for i in range(-7,0):
            mark(*q[HIST][i],HIST,2.0)
        text(283,105,'History',TEAL,7.6,True)
        seg(311,102,316,100,TEAL,.7)
        scale(279,152)
    else:
        header(2,10.8,'a','ETH, field recording')
        scale(87,151)
    # Each faint connector is the spatial error of D24 at one time.
    line([q[D][i] for i in range(13)]+[q[REC][i] for i in range(11,0,-1)],'none',0,'#E1EFF8',closed=True)
    for i in range(1,12):
        line([q[D][i],q[REC][i]],'#90B7CF',.56)
    for key,width in ((A,1.15),(B,1.35),(D,1.55),(REC,1.55)):
        line([q[key][i] for i in range(13)],COL[key],width,dash=DASH[key])
        for i in range(1,12):
            if i!=5:
                mark(*q[key][i],key,1.85 if key==REC else 1.56,WHITE,.42)
    line([q[D][5],q[REC][5]],WHITE,3.2)
    line([q[D][5],q[REC][5]],TEAL,1.85)
    for k in (A,B,D,REC):
        mark(*q[k][5],k,3.2,WHITE,.8)
    now=q[REC][0]
    x,y=now
    circle(x,y,3.9,WHITE,TEAL,1.35)
    circle(x,y,1.9,TEAL)
    if right:
        walker(x+1,y-10)
    else:
        walker(x-3,y-5.7)
    text(x,y+13,'Now',TEAL,7.4,True,'middle')
    x,y=q[REC][12]
    goal(x,y)
    if right:
        text(x+9,y+1,'End',DARK,7.4,True)
    else:
        text(x-10,y-6,'End',DARK,7.4,True,'end')
    group('step-five-'+window)
    zoom(q,errors,right)
    close()
    close()
    return errors

def legend():
    group('trajectory-key')
    for k,x,y,label in [(REC,8,25,'Recorded walk'),(B,8,37,'Minimum acceleration (B)'),
                        (A,8,49,'Chord (A)'),(D,8,61,'D24')]:
        seg(x,y,x+21,y,COL[k],1.4,DASH[k])
        mark(x+10.5,y,k,2.6)
        text(x+26,y+2.6,label,COL[k],7.6,True)
    close()

def profile(errors,right):
    group('distance-b' if right else 'distance-a')
    x0,x1=(300,513) if right else (28,241)
    y0,yt=231,181
    X=lambda i:x0+(x1-x0)*i/12
    Y=lambda e:y0-(y0-yt)*e/200
    rect(X(5)-5,yt,10,y0-yt,'#E0F1EE')
    for e in (0,100,200):
        seg(x0,Y(e),x1,Y(e),GRID if e else FAINT,.5 if e else .65)
        text(x0-4,Y(e)+2.6,str(e),MUTED,7.1,False,'end')
    seg(X(5),yt,X(5),y0,TEAL,.65,'2 2')
    text(x0-20,(yt+y0)/2,'Error (cm)',MUTED,7.3,True,'middle',-90)
    for i in range(13):
        seg(X(i),y0,X(i),y0+2.2,TEAL if i==5 else FAINT,.6)
        if i in (0,2,4,5,6,8,10,12):
            text(X(i),y0+10.6,str(i),TEAL if i==5 else MUTED,7.4,i==5,'middle')
    text((x0+x1)/2,y0+20,'Future step',MUTED,7.3,True,'middle')
    for key in (A,B,D):
        p=[(X(i),Y(v)) for i,v in enumerate(errors[key])]
        line(p,COL[key],1.25,dash=DASH[key])
        for i,(x,y) in enumerate(p):
            mark(x,y,key,2.9 if i==5 else 1.65,WHITE,.6 if i==5 else .36)
    close()

def example(key,y):
    d=results[key]
    a,r,v=[float(d[k]) for k in ('chord','R','D24')]
    share=(a-r)/(a-v)
    x0,x1=15,183
    xm=x0+(x1-x0)*share
    group('gain-'+key)
    text(x0,y,names[key],DARK,8.7,True)
    text(x1,y+1,f'{100*share:.1f}%',RED,12.1,True,'end')
    text(x0,y+16,f'Chord  {a:.2f}',VIOLET,7.7,True)
    text(x1,y+16,f'D24  {v:.2f}',BLUE,7.7,True,'end')
    rect(x0,y+23,xm-x0,11,RED)
    rect(xm,y+23,x1-xm,11,BLUE)
    seg(xm,y+23,xm,y+34,WHITE,.8)
    text((x0+xm)/2,y+31.1,f'{a-r:.2f} cm',WHITE,7.3,True,'middle')
    if share<.85:
        text((xm+x1)/2,y+31.1,f'{r-v:.2f} cm',WHITE,7.3,True,'middle')
    line([(xm,y+35),(xm,y+42),(xm-8,y+42)],RED,.75)
    text(xm-11,y+44.6,f'Rule B  {r:.2f}',RED,7.7,True,'end')
    close()

def signed(n,d):
    return f'{n:+.{d}f}'.replace('-','−')

def forest(keys,y0,dy,lo,hi,ticks,unit):
    x0,x1=272,494
    X=lambda value:x0+(x1-x0)*(value-lo)/(hi-lo)
    bottom=y0+(len(keys)-.5)*dy
    top=y0-.5*dy
    for t in ticks:
        x=X(t)
        seg(x,top,x,bottom,MUTED if t==0 else GRID,.9 if t==0 else .55)
        seg(x,bottom,x,bottom+2.4,MUTED,.55)
        text(x,bottom+10.7,f'{t:g}'.replace('-','−'),MUTED,7.15,False,'middle')
    seg(x0,bottom,x1,bottom,FAINT,.6)
    text(514,bottom+10.7,unit,MUTED,7.15,True,'end')
    for i,key in enumerate(keys):
        group('paired-'+key)
        row=results[key]
        assert row['unit']==unit
        label=names[key]
        rules=set(row['train_rules'].split())
        assert len(rules)==1
        rule=next(iter(rules))
        mean,l,h=[float(row[k]) for k in ('R_minus_D24','simlo','simhi')]
        assert lo<=l<=mean<=h<=hi
        c=RED if mean<0 else BLUE
        y=y0+i*dy
        text(200,y+2.55,label,DARK,7.6,key in ('solo','univ'))
        text(262,y+2.55,rule,MUTED,7.25,True,'middle')
        rect(min(X(0),X(mean)),y-2.2,abs(X(mean)-X(0)),4.4,'#F9DBD0' if mean<0 else '#D7E8F5')
        seg(X(l),y,X(h),y,c,1.15)
        for value in (l,h):
            seg(X(value),y-2.25,X(value),y+2.25,c,.9)
        mark(X(mean),y,B if mean<0 else D,2.65 if X(h)-X(l)>10 else 1.76,WHITE,.48)
        s=signed(mean,3 if unit=='px' else 2)
        length=19.5 if len(s)==5 else 23.7
        label_x=X(l)-4-length if mean<0 else X(h)+4
        rect(label_x-1.8,y-4.2,length+3.6,8.4,WHITE)
        text(label_x,y+2.65,s,c,7.6,True)
        close()

def panel_c():
    group('aggregate-comparison')
    seg(1,258,W-1,258,GRID,.7)
    header(2,273,'c','Share of D24’s gain over the chord')
    text(15,285,'recovered by rule B',DARK,8.8,True)
    text(15,301,'Average displacement error (cm)',MUTED,7.5,True)
    example('univ',322)
    example('solo',396)
    text(200,273,'Difference in ADE (R − D24)',DARK,8.8,True)
    text(200,285,'Setting',MUTED,7.15,True)
    text(262,285,'R',MUTED,7.15,True,'middle')
    text(272,285,'Mean and simultaneous 95% confidence interval',MUTED,7.15,True)
    for x,c,k,label in [(357,RED,B,'Rule R lower'),(440,BLUE,D,'D24 lower')]:
        mark(x,270.4,k,2.8)
        text(x+7,273,label,c,7.6,True)
    forest(['eth','hotel','univ','zara1','zara2','station'],296,12.1,-3.05,2.52,[-3,-2,-1,0,1,2],'cm')
    forest(['solo','spain','japan'],384,12.25,0,36,[0,10,20,30],'cm')
    forest(['sdd'],437.5,12.1,0,.5,[0,.1,.2,.3,.4,.5],'px')
    close()

rect(0,0,W,H,WHITE)
ea=spatial('ETH1064',False)
eb=spatial('Spain1377',True)
legend()
profile(ea,False)
profile(eb,True)
panel_c()
add('</svg>')
target=ROOT.parent/'fig'/'figS5.svg'
target.write_text('\n'.join(svg),encoding='utf-8')
subprocess.run(['inkscape',str(target),'--export-area-page','--export-filename='+str(target.with_suffix('.pdf'))],check=True)
