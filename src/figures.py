"""Figure 1: cumulative description curve of the scoring set, with the 1995 fits (M1, M2) projected to 2056
and the published forecasts; post-1995 species labelled."""
import json, pathlib, sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import models as M
R = pathlib.Path(__file__).resolve().parents[1]
res = json.loads((R / 'results/results.json').read_text()); S = res['scoring_set']
x = pd.read_csv(R / f'results/species_{S}.csv')
yrs = np.arange(1828, 2027); N0 = (x.year <= 1828).sum()
cum = np.array([(x.year <= y).sum() for y in yrs])
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.step(yrs, cum, where='post', color='k', lw=1.6, label=f'Described species, {S} (N={len(x)})')
f1 = res['fits'][f'{S}|C2']['M1']; f2 = res['fits'][f'{S}|C2']['M2']
n95 = ((x.year >= 1829) & (x.year <= 1995)).sum(); tt = np.arange(1829, 2057)
ax.plot(tt, N0 + (n95 + f1['m_hat']) * M.P(tt + 1 - 1828, f1['theta'], f1['beta']), color='C0', ls='--',
        label=f"Solow-Smith model fitted to 1829-1995 (m-hat {f1['m_hat']:.1f} left)")
ax.plot(tt, N0 + M.hyp(tt - 1828, f2['a'], f2['b']), color='C1', ls=':',
        label=f"Paxton-style hyperbola fitted to 1829-1995 ({f2['remaining']:.0f} left)")
ax.axvline(1995.5, color='grey', lw=.8); ax.text(1996.5, cum.min() + 5, 'forecasts\nmade', fontsize=8, color='grey')
post = x[x.year >= 1996].sort_values('year')
ax.scatter(post.year, [(x.year <= y).sum() for y in post.year], color='C3', s=14, zorder=5,
           label=f'Described 1996-2026 ({len(post)})')
txt = '\n'.join(f"{int(r.year)}  {r.valid_name}" for _, r in post.iterrows())
ax.text(0.02, 0.97, 'New since 1996:\n' + txt, transform=ax.transAxes, va='top', fontsize=7, color='C3',
        family='monospace')
ax.set_xlim(1820, 2060); ax.set_xlabel('Year of formal description'); ax.set_ylabel('Cumulative species')
ax.set_title('Large (>2 m) open-water marine animals: description record vs the 1995 forecasts', fontsize=10)
ax.legend(loc='lower right', fontsize=8); fig.tight_layout()
(R / 'figures').mkdir(exist_ok=True); fig.savefig(R / 'figures/fig1_description_curve.png', dpi=160)
print('ok')
