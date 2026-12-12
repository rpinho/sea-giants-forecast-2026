"""Models frozen in FREEZE.txt.
M1 Solow & Smith 2005; M2 Paxton-style rectangular hyperbola on the cumulative record."""
import numpy as np
from scipy.optimize import minimize, curve_fit
from scipy.stats import binom, poisson

ORIGIN = 1828

# ---------------- M1 ----------------
def G(t, beta):
    return t if abs(beta) < 1e-10 else np.expm1(beta * t) / beta

def P(t, theta, beta):
    g = G(t, beta)
    return g / (theta + g)  # = 1 - theta/(theta+G), written without cancellation (C0 fix)

def logp(t, theta, beta):
    return np.log(theta) + beta * t - 2 * np.log(theta + G(t, beta))

def nll(par, t, t0):
    theta, beta = np.exp(par[0]), par[1]
    if theta + G(t0, beta) <= 0: return 1e12
    v = -(logp(t, theta, beta).sum() - len(t) * np.log(P(t0, theta, beta)))
    return v if np.isfinite(v) else 1e12

def canon(theta, beta):
    """Exact twin (DEVIATIONS D3): (theta', -b) with b>0 gives the same likelihood as
    (theta, b), theta = (1 - 1/(b theta' + 1))/b. Map every beta<0 fit to the published beta>0 branch,
    on which m-hat counts only species that are eventually discoverable. Future counts are identical."""
    if beta >= 0: return theta, beta
    b = -beta; d = b * theta + 1
    return (1 - 1 / d) / b, b

def fit_m1(t, t0):
    t = np.asarray(t, float)
    best = None
    for lt in np.log([5, 20, 50, 150, 500, 2000]):
        for b in [-0.02, 0.0, 0.01, 0.02, 0.04]:
            r = minimize(nll, [lt, b], args=(t, t0), method='Nelder-Mead',
                         options=dict(xatol=1e-8, fatol=1e-10, maxiter=20000))
            if best is None or r.fun < best.fun: best = r
    theta, beta = canon(np.exp(best.x[0]), best.x[1])
    n = len(t); Pt0 = P(t0, theta, beta)
    m = n * (1 - Pt0) / Pt0
    return dict(theta=theta, beta=beta, n=n, t0=t0, P0=Pt0, m=m, mu=upper_m(n, Pt0), nll=best.fun)

def upper_m(n, Pt0, alpha=0.05, mmax=100000):
    # eq. (3.3) read as the LARGEST m with P(Bin(m+n, P) <= n) >= alpha (the literal 'smallest' is m=0);
    # this reading reproduces the published bound 16 for n=117, P=0.92 (DEVIATIONS D2)
    if not (0 < Pt0 < 1): return np.inf
    m = 0
    while m < mmax and binom.cdf(n, m + 1 + n, Pt0) >= alpha: m += 1
    return m if m < mmax else np.inf

def expected_future_m1(f, t2):
    return (f['n'] + f['m']) * (P(t2, f['theta'], f['beta']) - f['P0'])

def q_future(f, t2):
    return (P(t2, f['theta'], f['beta']) - f['P0']) / (1 - f['P0'])

def simulate_times(N, theta, beta, rng):
    u = rng.random(N)
    g = theta * u / (1 - u)
    t = np.log1p(beta * g) / beta if abs(beta) > 1e-10 else g
    return np.ceil(t)  # integer year index, as in the data (t = year - 1828)

def boot_m1(f, t2, B=2000, seed=20261212):
    rng = np.random.default_rng(seed)
    N = f['n'] + int(round(f['m']))
    fut, ms = [], []
    for _ in range(B):
        ts = simulate_times(N, f['theta'], f['beta'], rng)
        rec = ts[ts < f['t0']]  # descriptions in years <= T
        if len(rec) < 5: continue
        fb = fit_m1(rec, f['t0']) if B <= 0 else fit_m1_fast(rec, f['t0'], f)
        mb = int(round(fb['m'])); qb = q_future(fb, t2)
        fut.append(rng.binomial(mb, min(max(qb, 0), 1)) if mb > 0 else 0); ms.append(fb['m'])
    fut = np.array(fut)
    return dict(pi=(np.quantile(fut, .025), np.quantile(fut, .975)), mean=fut.mean(), B=len(fut),
                m_pi=(np.quantile(ms, .025), np.quantile(ms, .975)), draws=fut)

def fit_m1_fast(t, t0, start):
    """Same ML, warm-started from the parent fit (plus two fallback starts) for bootstrap speed."""
    t = np.asarray(t, float); best = None
    for x0 in ([np.log(start['theta']), start['beta']], [np.log(20), 0.01], [np.log(200), 0.03]):
        r = minimize(nll, x0, args=(t, t0), method='Nelder-Mead',
                     options=dict(xatol=1e-7, fatol=1e-9, maxiter=8000))
        if best is None or r.fun < best.fun: best = r
    theta, beta = canon(np.exp(best.x[0]), best.x[1])
    n = len(t); Pt0 = P(t0, theta, beta)
    return dict(theta=theta, beta=beta, n=n, t0=t0, P0=Pt0, m=n * (1 - Pt0) / Pt0)

# ---------------- M2 ----------------
def hyp(t, a, b):
    return a * t / (b + t)

def fit_m2(years, T):
    """years: description years in 1829..T. Cumulative (excluding N0) fitted at t = 1..T-1828."""
    tt = np.arange(1, T - ORIGIN + 1)
    cnt = np.bincount(np.asarray(years) - ORIGIN, minlength=T - ORIGIN + 1)[1:T - ORIGIN + 1]
    cum = np.cumsum(cnt)
    return _fit_cum(tt, cum)

def _fit_cum(tt, cum):
    best = None
    for b0 in [10, 50, 150, 500, 2000]:
        try:
            p, _ = curve_fit(hyp, tt, cum, p0=[cum[-1] * (b0 + tt[-1]) / tt[-1], b0],
                             bounds=([1e-6, 1e-6], [1e7, 1e7]), maxfev=20000)
            sse = ((hyp(tt, *p) - cum) ** 2).sum()
            if best is None or sse < best[1]: best = (p, sse)
        except Exception:
            pass
    a, b = best[0]
    return dict(a=a, b=b, tT=tt[-1], obs=cum[-1], remaining=a - hyp(tt[-1], a, b), sse=best[1])

def expected_future_m2(f, T2):
    t2 = T2 - ORIGIN
    return hyp(t2, f['a'], f['b']) - hyp(f['tT'], f['a'], f['b'])

def boot_m2(years, T, T2, B=2000, block=10, seed=20261212):
    rng = np.random.default_rng(seed)
    n = T - ORIGIN
    cnt = np.bincount(np.asarray(years) - ORIGIN, minlength=n + 1)[1:n + 1]
    tt = np.arange(1, n + 1); out = []; rem = []
    for _ in range(B):
        idx = []
        while len(idx) < n:
            s = rng.integers(0, n); idx += [(s + k) % n for k in range(block)]
        c = cnt[np.array(idx[:n])]
        f = _fit_cum(tt, np.cumsum(c))
        e = hyp(T2 - ORIGIN, f['a'], f['b']) - hyp(n, f['a'], f['b'])
        out.append(rng.poisson(max(e, 0))); rem.append(f['remaining'])
    out = np.array(out)
    return dict(pi=(np.quantile(out, .025), np.quantile(out, .975)), mean=out.mean(),
                rem_pi=(np.quantile(rem, .025), np.quantile(rem, .975)), draws=out)
