"""Numerical companion to Supplementary Theorem 3 and Supplementary Note 8.

Input: ordered boundary marginals [(coordinates, masses), ...] with coordinates
of shape (m, 2). The first and last distributions are fixed point masses.
The method permits all couplings of the marginals and unrestricted planar
forecasts. It tests whether the minimax regret vanishes for equally weighted
absolute errors of secant speeds. It does not estimate a positive minimax value.

Requires NumPy and SciPy with HiGHS. This is a floating-point screening tool,
not an exact decision procedure. Resolve near ties analytically. In particular
a zero directional derivative can occur at a genuine common optimum. The
reported slope is a derivative of the sum, not the mean or a regret value.
"""
from itertools import combinations, product
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, csr_matrix, eye, hstack, kron, vstack


def solve(c, **kwargs):
    result = linprog(np.asarray(c), bounds=(0, None), method="highs",
                     options={"primal_feasibility_tolerance": 1e-9,
                              "dual_feasibility_tolerance": 1e-9}, **kwargs)
    if not result.success:
        raise ValueError(result.message)
    return result.x


def maximum(left, right, event):
    """Find the greatest mass of the indicated cells, along with a maximiser."""
    m, n = event.shape
    rows = kron(eye(m), np.ones((1, n)))
    cols = kron(np.ones((1, m)), eye(n))
    flat = event.astype(float).ravel()
    coupling = solve(-flat, A_eq=vstack([rows, cols]), b_eq=np.r_[left, right])
    return float(coupling @ flat), coupling.reshape(m, n)


def directions(j):
    for size in (1, 2):
        for ix in combinations(range(j), size):
            for signs in product((-1, 1), repeat=size):
                w = np.zeros(j)
                w[list(ix)] = signs
                yield w


def check(boundaries, durations, tol=1e-8, *, slope_tol=1e-8):
    """Screen a product-law optimum for directions of descent under other laws.

    Divide all distances by the largest anchor or adjacent-pair distance
    (use 1 if all vanish). Multiply derivatives w.r.t. original lengths by
    the shortest duration. tol and slope_tol are dimensionless, independent
    thresholds. Returned lengths and legacy slope fields use the input units.

    status: 'positive_regret' for a clearly negative minimum slope,
    'robust_common_optimum' for a clearly positive minimum or no feasible ray,
    'inconclusive' at the boundary or for unresolved constraints. Here robust
    describes a numerical margin only. The legacy zero_within_tolerance is
    tri-state (False, True, None respectively). Even a decisive screen can
    depend on LP conditioning, atom ties and the accuracy of the input.
    """
    dt = np.asarray(durations, dtype=float)
    J = dt.size
    if dt.ndim != 1 or J < 1 or len(boundaries) != J+1 or not (
            np.isfinite(dt).all() and (dt > 0).all() and np.isfinite([tol, slope_tol]).all()
            and min(tol, slope_tol) > 0):
        raise ValueError("Provide J+1 marginals, J positive durations and positive tolerances.")
    pos, mass = [], []
    for x, p in boundaries:
        x, p = np.asarray(x, dtype=float), np.asarray(p, dtype=float)
        if (p.ndim != 1 or x.shape != (p.size, 2) or not np.isfinite(x).all()
                or not np.isfinite(p).all() or (p < 0).any() or abs(p.sum()-1) > 1e-10):
            raise ValueError("Invalid planar marginal.")
        pos.append(x[p > 0])
        mass.append(p[p > 0] / p.sum())
    if len(pos[0]) != 1 or len(pos[-1]) != 1:
        raise ValueError("Each anchor must be a single point.")
    d = np.hypot(*(pos[0][0] - pos[-1][0]))
    D = [np.hypot(x[:, None, 0] - y[None, :, 0], x[:, None, 1] - y[None, :, 1])
         for x, y in zip(pos, pos[1:])]
    scale = max(d, *(m.max() for m in D)) or 1.0
    if not np.isfinite(scale):
        raise ValueError("Rescale the input coordinates to avoid overflow.")
    d /= scale
    D = [m / scale for m in D]
    time_scale = dt.min()
    weights = time_scale / dt
    # First J variables are lengths. One absolute-deviation variable per atom pair.
    u = np.concatenate([m.ravel() for m in D])
    costs = np.concatenate([np.outer(mass[i], mass[i+1]).ravel()*weights[i]
                            for i in range(J)])
    z = np.repeat(np.arange(J), [m.size for m in D])
    incidence = coo_matrix((np.ones(u.size), (np.arange(u.size), z)), shape=(u.size, J))
    poly = np.vstack([-np.ones(J), 2*np.eye(J)-1])
    rhs = np.r_[-d, np.full(J, d)]
    constraints = vstack([hstack([poly, csr_matrix((J+1, u.size))]),
                          hstack([incidence, -eye(u.size)]),
                          hstack([-incidence, -eye(u.size)])]).tocsr()
    ell = solve(np.r_[np.zeros(J), costs], A_ub=constraints,
                b_ub=np.r_[rhs, u, -u])[:J]
    choices = []
    for j in range(J):
        choices.append({sign: maximum(mass[j], mass[j+1],
                                      sign*(D[j]-ell[j]) > tol)
                        for sign in (-1, 1)})
    slack = rhs - poly @ ell
    active = slack <= tol
    # Exact ties are common in this LP. Flag nonzero near-ties outside a
    # roundoff band; values inside that band are assumed tied, not certified.
    gaps = np.r_[ell, slack, u - ell[z]]
    eps = 32 * np.finfo(float).eps * max(1., ell.sum())
    warnings = []
    if np.any((np.abs(gaps) > eps) & (np.abs(gaps) <= tol)):
        warnings.append("unresolved length, active constraint or distance atom")
    if min(ell.min(), slack.min()) < -tol:
        warnings.append("LP feasibility residual")
    if costs.min() <= 1e-9:
        warnings.append("product-law weight at or below LP tolerance")
    if min(tol, slope_tol) <= 1e-9:
        warnings.append("requested threshold at or below LP tolerance")
    candidates = []
    for w in directions(J):
        if np.any(w[ell <= tol] < 0) or np.any(poly[active] @ w > 0):
            continue
        slopes = [(1-2*choices[j][int(w[j])][0])*weights[j] for j in range(J) if w[j]]
        candidates.append((float(sum(slopes)), w))
    best, vec = min(candidates, key=lambda row: row[0], default=(np.inf, np.zeros(J)))
    if abs(best) <= slope_tol:
        warnings.append("minimum scaled slope within the review band")
    status = ("inconclusive" if warnings else
              "positive_regret" if best < -slope_tol else "robust_common_optimum")
    # Join the witness matrices in time order by row normalisation, as in Note 8.
    witness = ([choices[j][int(vec[j]) or 1][1] for j in range(J)]
               if status == "positive_regret" else None)
    verdict = None if warnings else status == "robust_common_optimum"
    return {"lengths": ell * scale, "zero_within_tolerance": verdict,
            "status": status, "review_reasons": warnings,
            "minimum_tested_slope_of_sum": best / time_scale,
            "minimum_scaled_slope_of_sum": best, "direction": vec,
            "length_scale": scale, "time_scale": time_scale,
            "witness_matrices": witness,
            "slopes": [(v / time_scale, w) for v, w in candidates]}


if __name__ == "__main__":
    # Checks use only the analytical examples in the paper.
    def on_line(xs, ps):
        return ([(x, 0.) for x in xs], ps)

    start, stop = on_line([0.], [1.]), on_line([1.], [1.])
    def three_steps(p):
        return check([start, on_line([0,1], [1-p,p]), on_line([0,1], [p,1-p]),
                      stop], [1.,1.,1.])

    example = three_steps(1/3)
    assert example["status"] == "inconclusive"
    assert example["zero_within_tolerance"] is None
    assert np.allclose(example["lengths"], [0,1,0])
    assert np.allclose(sorted(x[0] for x in example["slopes"]),
                       [0,0,1/3,1/3,2/3,4/3,4/3])
    print("Supplementary Figure 8. Seven directions verified. At p=1/3 the analytical proof "
          "gives a common optimum (0,1,0) despite the inconclusive screen.")
    assert three_steps(.3)["status"] == "robust_common_optimum"
    moved = three_steps(.4)
    # For p=2/5, 2-6p = -2/5 before averaging over the three segments.
    assert moved["status"] == "positive_regret"
    slope, = [v for v, w in moved["slopes"] if np.array_equal(w, [1,-1,0])]
    assert np.isclose(slope, -2/5, atol=1e-12, rtol=0)
    assert np.isclose(moved["minimum_tested_slope_of_sum"], -2/5)
    perturbed = three_steps(1/3 + 1e-9)
    assert perturbed["status"] == "inconclusive"
    assert np.isclose(perturbed["minimum_scaled_slope_of_sum"], -6e-9,
                      atol=1e-12, rtol=0)
    print("Supplementary Figure 8. At p=0.4 the summed slope along (1,-1,0) is -0.4. "
          "At p=1/3+1e-9 the screen flags the negative slope for review.")
    anchors = [start]
    for j in (1,2,3):
        offsets = [-2, -1 if j == 2 else 0, 1]
        anchors.append(on_line([1.2*j + .06*k for k in offsets], [.4,.2,.4]))
    anchors.append(on_line([4.8], [1.]))
    second = check(anchors, [1.2]*4)
    assert second["status"] == "positive_regret"
    for j, mat in enumerate(second["witness_matrices"]):
        assert np.allclose(mat.sum(axis=1), anchors[j][1])
        assert np.allclose(mat.sum(axis=0), anchors[j+1][1])
    print("Supplementary Theorem 1. Full coupling family has positive regret. Witness margins verified.")

