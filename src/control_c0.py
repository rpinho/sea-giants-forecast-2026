"""C0 synthetic recovery of M1 (FREEZE): 500 records, theta 52.6, beta 0.013, N=127 at 1828, t0=169."""
import numpy as np, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from models import simulate_times, fit_m1, P
R = pathlib.Path(__file__).resolve().parents[1]
rng = np.random.default_rng(20261212)
th, be, N, t0 = 52.6, 0.013, 127, 169
res = []
for i in range(500):
    ts = simulate_times(N, th, be, rng); rec = ts[ts < t0]
    f = fit_m1(rec, t0); left = N - len(rec)
    res.append((len(rec), left, f['m'], f['mu']))
a = np.array(res, float)
med = float(np.median(a[:, 2])); cov = float(np.mean(a[:, 1] <= a[:, 3]))
out = dict(true_left_mean=float(a[:, 1].mean()), n_mean=float(a[:, 0].mean()), median_mhat=med,
           mean_mhat=float(a[:, 2].mean()), coverage_upper=cov,
           PASS=bool(7 <= med <= 14 and cov >= 0.8))
# sanity: published parameters reproduce P(t0)=0.92, m=10.2 for n=117
Pp = P(169, th, be); out['published_P169'] = Pp; out['published_mhat_n117'] = 117 * (1 - Pp) / Pp
print(json.dumps(out, indent=1))
(R / 'results').mkdir(exist_ok=True); (R / 'results/C0_synthetic.json').write_text(json.dumps(out, indent=1))
