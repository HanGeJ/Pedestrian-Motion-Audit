"""Rebuild the reported paired means from the archived R18 sufficient statistics.
The default uses only the standard library. No network, models or training are needed.
Run with --intervals for a deterministic replay of the original NumPy confidence band.
"""
from pathlib import Path
from hashlib import sha256
import csv,sys,json,math,re
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent
def rows(name):
    with (root/'results'/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def check(x,y,tol=1e-8):
    if not math.isclose(float(x),float(y),abs_tol=tol,rel_tol=1e-10):
        raise ValueError(f'{x} vs {y}')
def checkfiles():
    for line in (root/'SHA256SUMS.txt').read_text().splitlines():
        digest,path=line.split()
        if sha256((root/path).read_bytes()).hexdigest()!=digest: raise ValueError(path)
sources=['station','solo','spain','japan']
def recover(intervals=False):
    checkfiles()
    group=rows('interaction_groups.csv')
    entries=rows('interaction.csv')
    assert len(entries)==40 and len(group)==580
    # Each block row contains sums across all three fitted seeds.
    # Dividing numerator and count by three leaves the block-weighted ratio unchanged.
    for g in group:
        check(float(g['rad'])+float(g['cross']),g['raw'],1.e-6)
    draws=[]
    if intervals: import numpy as np
    for idx,source in enumerate(sources):
        for pair in ['decision','rule']:
            arr=sorted([x for x in group if x['domain']==source and x['pair']==pair],key=lambda v:int(v['block']))
            m=len(arr)
            assert len({x['block'] for x in arr})==m
            n=sum(int(x['n'])for x in arr)
            if intervals:
                W=np.random.default_rng(18471+idx).multinomial(m,np.full(m,1/m),size=20000)
                den=W@(np.array([float(x['n'])for x in arr])/3.)
            for key in ['raw','center','rad','cross','reflect']:
                cell,=[x for x in entries if x['domain']==source and x['contrast']==pair+'_'+key]
                obs=[float(x[key]) for x in arr]
                est=math.fsum(obs)/n
                check(est,cell['estimate'])
                check(n/3,cell['n']);check(m,cell['groups'])
                check(sum(v>0 for v in obs),cell['positive'])
                for sign,field in [(-1,'simlo'),(1,'simhi')]:
                    check(est+sign*float(cell['se'])*float(cell['critical']),cell[field])
                if intervals:
                    z=(W@(np.array(obs)/3.))/den
                    sd=z.std(ddof=1);check(sd,cell['se'])
                    check(np.quantile(z,.025),cell['lo']);check(np.quantile(z,.975),cell['hi'])
                    draws.append(np.abs(z-est)/max(1.e-13,sd))
                cell['estimate']=est
    if intervals:
        c=np.quantile(np.max(draws,axis=0),.95)
        for row in entries:check(c,row['critical'])
        print(f'Original simultaneous multiplier over all 40 columns: {c:.10f}')
    return entries
def example():
    # The original SVG uses equal axis scales. Read its first panel only.
    ax=ET.parse(root/'results/example.svg').find('.//*[@id="axes_1"]')
    def xy(g):
        return [(float(a),float(b))for a,b in re.findall(r'[ML]\s+([0-9.]+)\s+([0-9.]+)',g[0].get('d'))]
    def tick(num):
        return xy(ax.find('.//*[@id="xtick_'+str(num)+'"]')[0])[0][0]
    scale=(tick(5)-tick(4))/2.  # 0 m to +2 m
    item=json.loads((root/'results/example.json').read_text())
    raw=[xy(ax.find('.//*[@id="line2d_'+str(k)+'"]'))for k in [20,21,22]]
    x0,y0=raw[0][0]
    recorded,full,rule=[ [((x-x0)/scale,(y0-y)/scale) for x,y in line]for line in raw]
    assert len(recorded)==len(full)==len(rule)==13
    check(math.dist(full[-1],rule[-1]),0)
    check(100*math.dist(full[-1],recorded[-1]),item['FDE'],1e-4)
    guide=[tuple(x+t*(b-a)/12. for x,b,a in zip(row,full[-1],recorded[-1]))for t,row in enumerate(recorded)]
    for label,target in [('raw',recorded),('aligned',guide)]:
        for path,score in zip((full,rule),item[label]):
            check(sum(math.dist(a,b) for a,b in zip(path,target))*100./12,score,1e-4)
    return recorded,full,rule,guide,item
def values(entries,source):
    return {row['contrast'][5:]:row['estimate'] for row in entries if row['domain']==source and row['contrast'].startswith('rule_')}
def report():
    entries=recover('--intervals'in sys.argv)
    print('Source, windows x seeds, raw, centred, denominator change, radial, cross (cm)')
    lines=[]
    for key in sources:
        u=values(entries,key)
        n=sum(int(x['n'])for x in rows('interaction_groups.csv')if x['domain']==key and x['pair']=='rule')
        vals=[u['raw'],u['center'],u['rad']-u['center'],u['rad'],u['cross']]
        check(vals[0],vals[3]+vals[4])
        print(f'{key:8}',n,*[f'{x:+.8f}'for x in vals])
        bands=[row for row in rows('error_bins.csv') if row['domain']==key]
        nn=sum(int(x['N']) for x in bands)
        check(n,nn)
        check(sum(float(x['gain'])for x in bands)/nn,u['raw'])
        for ii in (False,True):
            sub=[r for r in bands if (int(r['band'])==4)==ii]
            cnt=sum(int(r['N'])for r in sub)
            num=math.fsum(float(r['gain'])for r in sub)
            lines.append((key,'>=4'if ii else'<4',cnt,cnt/nn,num/cnt,num/nn))
    print('Source, band (m), n, share, mean (cm), contribution (cm)')
    for s,k,n,x,y,z in lines:print(f'{s:8} {k:3} {n:6} {x:.8f} {y:+.8f} {z:+.8f}')
    print('Original illustrated window:',example()[-1])
    print('Verified the archived files, all group identities, 40 estimates and the illustrated trajectories.')
if __name__=='__main__':report()
