"""Endpoint-preserving analytic controls for 8 observed and 12 predicted frames.

Public functions have no access to the recorded future except evaluation-only
hull_distance. Run 'python expanded.py ROOT' to check geometry and reproduce
the exact-endpoint diagnostics where ROOT/NC15/{inputs,scores} are present.
"""
import numpy as np
from rules9 import curves, KEYS

NAMES = tuple(KEYS) + ('Arc', 'CTRV', 'Vline', 'Varc', 'Stop', 'Mirror')
T = np.arange(1, 13, dtype=np.float64)[None, :]
U = T/12.
W4 = np.array([-3., -1., 1., 3.])/10.


def _length(v):
    return np.sqrt(np.sum(v*v, -1))


def _div(a,b):
    return np.divide(a,b,out=np.zeros_like(a),where=b>1.e-12)


def _rot(v,phi):
    """Counterclockwise rotation, with broadcastable angles in radians."""
    return v*np.cos(phi)[...,None] + np.stack([-v[...,1],v[...,0]],-1)*np.sin(phi)[...,None]


def _angle(a,b):
    """Signed short angle. Coincident, absent or opposed directions give zero."""
    cross = a[...,0]*b[...,1]-a[...,1]*b[...,0]
    dot = (a*b).sum(-1)
    return np.where(np.abs(cross) <= 1.e-12*np.maximum(1.,np.abs(dot)),0.,np.arctan2(cross,dot))


def _arc(chord,phi,u):
    return _rot(chord[:,None], (u-1.)*phi)*(u*np.sinc(u*phi/np.pi)/np.sinc(phi/np.pi))[...,None]


def _hermite(d,v0,v1):
    s = U[...,None]
    return (3.-2.*s)*s*s*d[:,None]+12.*s*(1.-s)*((1.-s)*v0[:,None]-s*v1[:,None])


def paths(x,g):
    """Return float64 [N,len(NAMES),12,2] from [N,8,2] and [N,2]."""
    x, g = np.asarray(x,dtype=np.float64), np.asarray(g,dtype=np.float64)
    if x.shape!=(len(x),8,2) or g.shape!=(len(x),2):
        raise ValueError("Expected [N,8,2] histories and [N,2] endpoints.")
    old = curves(x,g[:,None],1.)
    o = x[:,-1]
    d = g-o
    vel = np.diff(x,axis=1)
    v4 = np.einsum('i,nij->nj',W4,x[:,-4:]-o[:,None])
    last = vel[:,-1]
    speed = _length(v4)
    D = _length(d)
    # Half-angle between the last secant and the target chord.
    phi = np.clip(_angle(last,d),-3*np.pi/4,3*np.pi/4)[:,None]
    arc = _arc(d,phi,U)
    # Estimate a constant turn per frame from all consecutive velocity pairs.
    a, b = vel[:,:-1],vel[:,1:]
    cross = (a[...,0]*b[...,1]-a[...,1]*b[...,0]).sum(1)
    dot = (a*b).sum((1,2))
    angle = np.where(np.abs(cross)<=1.e-12*np.maximum(1.,np.abs(dot)),0.,np.arctan2(cross,dot))
    omega = np.clip(angle,-np.pi/6,np.pi/6)[:,None]
    accum = np.cumsum(_rot(last[:,None],T*omega),axis=1)
    ctrv = accum+(U**2)[...,None]*(d[:,None]-accum[:,-1:])
    # Constant tangential acceleration on a chord or a turning arc.
    s0 = np.clip(_div(12*(v4*d).sum(1),D**2),0.,2.)[:,None]
    vline = (U+(s0-1.)*U*(1.-U))[...,None]*d[:,None]
    phi2 = np.clip(_angle(_rot(last,.5*omega[:,0]),d),-3*np.pi/4,3*np.pi/4)[:,None]
    s1 = np.clip(_div(12*speed,D)[:,None]*np.sinc(phi2/np.pi),0.,2.)
    varc = _arc(d,phi2,U+(s1-1.)*U*(1.-U))
    # Cubic minimum integrated squared acceleration for two terminal velocities.
    stop = _hermite(d,v4,np.zeros_like(v4))
    unit = _div(d,D[:,None])
    reflected = 2.*unit*(unit*v4).sum(1,keepdims=True)-v4
    mirror = _hermite(d,v4,reflected)
    values = [old[k][:,0] for k in KEYS]
    values.extend(o[:,None]+p for p in (arc,ctrv,vline,varc,stop,mirror))
    out = np.stack(values,axis=1)
    out[:,:,-1] = g[:,None]
    return out


def _distance(z):
    """Distance to conv(z) in R2 from the origin, row-wise [B,M,2]."""
    # The origin is exterior iff a gap between directions exceeds pi.
    # Zero vectors are handled directly by the minimum over vertices.
    angles = np.sort(np.arctan2(z[...,1],z[...,0]),axis=1)
    gap = angles[:,0]+2*np.pi-angles[:,-1]
    if z.shape[1]>1:
        gap = np.maximum(gap,np.diff(angles,axis=1).max(1))
    sq = np.sum(z*z,-1)
    best = sq.min(1)
    use = (gap>np.pi) & (best>0.)
    r = np.zeros(len(z))
    if not np.any(use):
        return r
    z, best, sq = z[use], best[use], sq[use]
    # Only the closest face is needed. All edges are vertex-pair segments.
    for i in range(z.shape[1]-1):
        a = z[:,i]
        for j in range(i+1,z.shape[1]):
            b = z[:,j]
            dx,dy = b[:,0]-a[:,0], b[:,1]-a[:,1]
            den = dx*dx+dy*dy
            num = -(a[:,0]*dx+a[:,1]*dy)
            # Interior foot of the perpendicular. Endpoints tested above.
            keep = (num>0.) & (num<den)
            cross = a[:,0]*dy-a[:,1]*dx
            test = np.divide(cross*cross,den,out=best.copy(),where=keep)
            best = np.minimum(best,test)
    r[use] = np.sqrt(best)
    return r


def hull_distance(p,y):
    """Oracle lower bound in native distance units, [N,M,12,2],[N,12,2] -> [N]."""
    p,y = np.asarray(p,dtype=float),np.asarray(y,dtype=float)
    if p.ndim!=4 or p.shape[1]<1 or p.shape[2:]!=(12,2) or y.shape!=(len(p),12,2):
        raise ValueError("Expected [N,M,12,2] and [N,12,2].")
    if not (np.isfinite(p).all() and np.isfinite(y).all()):
        raise ValueError("Non-finite input.")
    result = np.empty(len(p))
    for s in range(0,len(p),1024):
        part = slice(s,s+1024)
        z = (p[part]-y[part,None]).transpose(0,2,1,3)
        result[part] = _distance(z.reshape(-1,p.shape[1],2)).reshape(-1,12).mean(1)
    return result


def _qa():
    from scipy.spatial import ConvexHull
    rng = np.random.default_rng(218)
    x = rng.normal(size=(200,8,2)).cumsum(1)
    g = rng.normal(size=(200,2))
    x[0] = 0.
    g[1] = x[1,-1]
    x[2] = np.arange(-7,1)[:,None]*[1.,0.]
    g[2] = [-6.,0.]
    p = paths(x,g)
    assert p.dtype==np.float64 and np.array_equal(p[:,:,-1],np.broadcast_to(g[:,None],p[:,:,-1].shape))
    q = paths(_rot(x,1.12)+[2.,-3.],_rot(g,1.12)+[2.,-3.])
    eq = np.abs(q-(_rot(p,1.12)+[2.,-3.])).max()
    assert eq<1e-10
    # Analytic circle with 0.08 rad per frame, radius 3. Last secant
    # differs by half a step from current tangent, so test _arc directly.
    t = np.arange(1,13)*.08
    target = np.stack([3*np.sin(t),3*(1-np.cos(t))],1)
    np.testing.assert_allclose(_arc(target[-1:],np.array([[t[-1]/2]]),U)[0],target,atol=1.e-12)
    z = rng.normal(size=(400,len(NAMES),2))+rng.normal(size=(400,1,2))*2
    dist = _distance(z)
    truth=[]
    for points in z:
        h = ConvexHull(points)
        if np.max(h.equations[:,-1])<=0.:
            truth.append(0.)
            continue
        v = points[h.simplices[:,0]]
        e = points[h.simplices[:,1]]-v
        t = np.clip(-(v*e).sum(1)/(e*e).sum(1),0.,1.)
        truth.append(_length(v+t[:,None]*e).min())
    qerr=np.abs(np.array(truth)-dist).max()
    assert qerr<1e-11
    np.testing.assert_allclose(_distance(np.array([[[0.,1.],[0.,1.]], [[-2.,0.],[1.,0.]],
                                                [[0.,1.],[0.,0.]], [[1.,1.],[-1.,1.]]])),
                               [1.,0.,0.,1.],atol=1.e-12)
    print("Max rotation/translation error",eq,"max Qhull error",qerr)
    return eq,qerr


def main():
    from pathlib import Path
    import csv
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("root",type=Path,help="directory including NC15/inputs and optionally NC15/scores")
    ap.add_argument("--out",type=Path,default=Path(__file__).resolve().parents[1]/"results"/"geometry.csv")
    args=ap.parse_args()
    eq,qerr=_qa()
    rows=[]
    for name in ('station','solo','spain','japan'):
        a=np.load(args.root/'NC15'/'inputs'/(name+'.npz'))
        x,y,f=a['x'],a['y'],a['fold']
        p=paths(x,y[:,-1])
        err=_length(p-y[:,None]).mean(-1)*100
        assert np.all(np.isfinite(p)) and np.max(np.abs(p[:,:,-1]-y[:,None,-1]))==0
        h7=hull_distance(p[:,:7],y)*100
        h13=hull_distance(p,y)*100
        assert np.all(h13<=h7+1e-8) and np.all(h7<=err[:,:7].min(1)+1e-8)
        assert np.all(h13<=err.min(1)+1e-8)
        scores=args.root/'NC15'/'scores'/(name+'_main_benchmark.npz')
        row=dict(domain=name,unit='cm',N=len(f),groups=len(np.unique(a['block'])),O7=err[:,:7].min(1).mean(),
                 O13=err.min(1).mean(),H7=h7.mean(),H13=h13.mean())
        if scores.exists():
            z=np.load(scores)
            np.testing.assert_allclose(err[:,:7],100*z['rule'][:7].T,atol=1.e-8,rtol=0.)
            row['D24']=z['err'][1,-1].mean()*100
            row['P6']=z['err'][0,2].mean()*100
        for m in (7,len(NAMES)):
            r=np.empty(len(y))
            chosen=[]
            for k in sorted(np.unique(f)):
                choice=err[f!=k,:m].mean(0).argmin()
                r[f==k]=err[f==k,choice]
                chosen.append(NAMES[choice])
            row['train_choice'+str(m)]=' '.join(chosen)
            row['R'+str(m)]=r.mean()
        row.update(dict(zip(NAMES,err.mean(0))))
        row.update(max_rigid_error=eq,max_qhull_error=qerr)
        rows.append(row)
        print(name, row['H7'],row['H13'],row['R7'],row['R13'],row['train_choice13'],flush=True)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    with args.out.open('w',newline='',encoding='utf-8') as csvfile:
        w=csv.DictWriter(csvfile,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    main()
