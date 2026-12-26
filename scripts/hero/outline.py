"""Find the painted figure: grey counts as background only when it connects to the picture's edge, so silver stays."""
import numpy as np
def reach(open_):
    """Cells of open_ that connect to the border, spread along whole rows and columns at a time."""
    r = np.zeros_like(open_); r[0] = open_[0]; r[-1] = open_[-1]; r[:, 0] = open_[:, 0]; r[:, -1] = open_[:, -1]
    ids = []
    for a in (open_, open_.T):
        edge = np.ones(a.shape, bool); edge[:, 1:] = a[:, 1:] != a[:, :-1]; ids.append(np.cumsum(edge.ravel()).reshape(a.shape))
    while True:
        n = r.sum()
        for t, k in enumerate(ids):
            q = r.T if t else r; hit = np.zeros(k[-1, -1]+1, bool); hit[k[q]] = True; q |= hit[k]
        r &= open_
        if r.sum() == n: return r
def figure(p, tol=.07):
    bg = np.median(p[:8].reshape(-1, 3), 0); return ~reach(np.abs(p-bg).max(2) <= tol)
