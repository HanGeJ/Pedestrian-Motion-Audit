"""Unfitted trajectory completions, applied independently per endpoint."""
import numpy as np

H = 12
T = np.arange(1, H + 1, dtype=np.float64)
U = (T / H)[None, None, :, None]
KEYS = ('A', 'B', 'Bjerk', 'C', 'Bfit', 'Cshort', 'Clong')


def _minimal(order):
    """Unit input velocity, zero displacement, free final derivatives."""
    # q[1-order:1] is the history implied by constant pre-horizon velocity.
    D = np.diff(np.eye(H + order), n=order, axis=0)
    hist = np.arange(1 - order, 1, dtype=np.float64)
    coef = np.linalg.lstsq(D[:, order:-1], -D[:, :order] @ hist, rcond=None)[0]
    return np.r_[coef, 0.][None, None, :, None]


_ACC = _minimal(2)
_JERK = _minimal(3)


def _slope(n):
    v = np.arange(n) - (n - 1) / 2
    return v / (v @ v)


_W4 = _slope(4)
_W8 = _slope(8)


def _bridge(rho):
    """Conditional integrated AR(1) shape on a unit velocity deviation."""
    # Relative to constant velocity from start to the specified endpoint:
    # w[j] = rho*w[j-1] + eps[j], j=1..H, with w[0]=1, sum(w[1:])=0.
    # The least-energy innovation vector is parallel to its endpoint gradient.
    j = np.arange(H)
    p = rho[:, None] ** j
    coeff = np.cumsum(p, axis=1)[:, ::-1]
    eps = -(rho * p.sum(1) / np.einsum('ij,ij->i', coeff, coeff))[:, None] * coeff
    v = np.ones(len(rho))
    out = np.empty_like(eps)
    for i in j:
        v = rho * v + eps[:, i]
        out[:, i] = v
    return np.cumsum(out, axis=1)[:, None, :, None]


def curves(x, g, scale):
    """x: [N,8,2], g: [N,K,2], absolute units in and out. Scale cancels."""
    x = np.asarray(x, dtype=np.float64)
    g = np.asarray(g, dtype=np.float64)
    if x.shape != (len(x), 8, 2) or g.ndim != 3 or g.shape[0] != len(x) or g.shape[2] != 2:
        raise ValueError('input dimensions')
    if not (np.isfinite(scale) and scale > 0 and np.isfinite(x).all() and np.isfinite(g).all()):
        raise ValueError('invalid input')
    o = x[:, -1, :]
    v = np.diff(x, axis=1)
    centered = x - o[:, None, :]
    v4 = np.einsum('i,nid->nd', _W4, centered[:, -4:])
    v8 = np.einsum('i,nid->nd', _W8, centered)
    # Cosine of the whole history with a constant-increment fit, clamped for roundoff.
    power = v.shape[1] * np.einsum('nid,nid->n', v, v)
    net_sq = np.einsum('ni,ni->n', centered[:, 0], centered[:, 0])
    rho = np.sqrt(np.clip(np.divide(net_sq, power, out=np.zeros_like(power), where=power > 0), 0., 1.))
    start = o[:, None, :]
    delta = g - start
    mean = delta / H
    a = start[:, :, None, :] + U * delta[:, :, None, :]
    a[:, :, -1] = g
    b = _bridge(rho)

    def complete(shape, velocity):
        q = a + shape * (velocity[:, None, :] - mean)[:, :, None, :]
        q[:, :, -1] = g
        return q

    return dict(A=a,
                B=complete(_ACC, v[:, -1]),
                Bjerk=complete(_JERK, v[:, -1]),
                C=complete(b, v4),
                Bfit=complete(_ACC, v4),
                Cshort=complete(_bridge(.5 * rho), v4),
                Clong=complete(b, v8))
