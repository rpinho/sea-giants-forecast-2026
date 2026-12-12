"""Controls C1-C3, published-forecast scoring (V1, V2), method verdicts (V3), new forecast (V4),
sensitivities S1-S7. Inputs: data/derived/species_all.csv + data/manual/*.csv. Outputs: results/."""
import numpy as np, pandas as pd, json, pathlib, sys, warnings
from multiprocessing import Pool
from scipy.stats import poisson, binom
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import models as M
warnings.filterwarnings('ignore')
R = pathlib.Path(__file__).resolve().parents[1]
OUT = R / 'results'; OUT.mkdir(exist_ok=True)
NOW = 2026

def load():
    g = pd.read_csv(R / 'data/derived/species_all.csv')
    g = g[g.ok].copy()
    g['src_note'] = 'FishBase/SLB v25.04 ' + g.src.astype(str) + ' ref ' + g.MaxLengthRef.astype(str)
    g['kind'] = 'db'
    # SMM mammals missing from SLB: literature lengths (pre-1996 and post-1995)
    ml = pd.read_csv(R / 'data/manual/mammal_lengths.csv')
    ml = ml[~ml.valid_name.isin(g.valid_name)]
    ml = ml.assign(ok=True, taxgrp='mammals', set_b=True, ltype='TL', kind='smm_lit')
    g = pd.concat([g, ml], ignore_index=True)
    # post-1995: only hand-verified decisions count (FREEZE "VERIFICATION OF POST-1995 SPECIES")
    v = pd.read_csv(R / 'data/manual/post1995_verified.csv')
    # unverified post-1995 DB rows (only possible below the 200 cm cut) are kept, flagged, and used only
    # in the 150 cm sensitivity
    g['unverified_post'] = (g.year >= 1996) & ~g.valid_name.isin(v.valid_name)
    g = g[~g.valid_name.isin(v.valid_name)]
    v = v.assign(ok=True, unverified_post=False)
    g = pd.concat([g, v[v.include == 1]], ignore_index=True)
    SHORT = {'SL', 'FL', 'ML', 'DL', 'SVL', 'CL'}
    g['major_s3'] = np.where(g.ltype.isin(SHORT), g.maxlen_cm * 1.2, g.maxlen_cm)
    g['year'] = g.year.astype(int)
    return g, v

def subset(g, cut=200, set_b=False, s3=False, taxgrp=None):
    x = g[(g.major_s3 if s3 else g.maxlen_cm) > cut]
    if cut >= 200 and not s3: assert not x.unverified_post.any(), x[x.unverified_post].valid_name.tolist()
    # unverified post-1995 DB rows (3 goatfish/flounder/barracuda at 142-155 cm SL, likely DB errors) are
    # never counted; S1-150 therefore counts post-1995 species among verified ones only
    x = x[~x.unverified_post.astype(bool)]
    if set_b: x = x[x.set_b.astype(bool)]
    if taxgrp: x = x[x.taxgrp == taxgrp]
    return x

def m1_block(years, T, T2, B=2000, mid=False):
    y = np.asarray(years); rec = y[(y >= 1829) & (y <= T)] - M.ORIGIN - (0.5 if mid else 0)
    t0 = T + 1 - M.ORIGIN
    f = M.fit_m1(rec, t0)
    out = dict(n=f['n'], theta=f['theta'], beta=f['beta'], m_hat=f['m'], m_u=f['mu'], P0=f['P0'])
    if T2:
        t2 = T2 + 1 - M.ORIGIN
        out['E_future'] = M.expected_future_m1(f, t2)
        if B:
            b = M.boot_m1(f, t2, B=B)
            out.update(PI=b['pi'], m_boot_PI=b['m_pi'], boot_mean=b['mean'])
    return out

def m2_block(years, T, T2, B=2000):
    y = np.asarray(years); y = y[(y >= 1829) & (y <= T)]
    f = M.fit_m2(y, T)
    out = dict(a=f['a'], b=f['b'], remaining=f['remaining'])
    if T2:
        out['E_future'] = M.expected_future_m2(f, T2)
        if B:
            b = M.boot_m2(y, T, T2, B=B)
            out.update(PI=b['pi'], remaining_PI=b['rem_pi'])
    return out

def count(years, a, b):
    y = np.asarray(years); return int(((y >= a) & (y <= b)).sum())

def verdict(n, pi):
    return 'BELOW' if n < pi[0] else ('ABOVE' if n > pi[1] else 'CONSISTENT')

def job(args):
    key, years, T, T2, B, mid = args
    return key, dict(M1=m1_block(years, T, T2, B, mid), M2=m2_block(years, T, T2, B) if not mid else None)

def jsonable(o):
    if isinstance(o, dict): return {k: jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [jsonable(v) for v in o]
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.floating,)): return float(o)
    return o

if __name__ == '__main__':
    g, v = load()
    sets = {'SET_A': subset(g), 'SET_B': subset(g, set_b=True)}
    res = dict(sets={})
    # C3 + scoring-set rule
    for k, x in sets.items():
        res['sets'][k] = dict(N=len(x), N_le1828=count(x.year, 0, 1828), N_1829_1995=count(x.year, 1829, 1995),
                              N_1951_1995=count(x.year, 1951, 1995), N_1996_2026=count(x.year, 1996, NOW))
        s = res['sets'][k]; s['D'] = abs(s['N_le1828'] - 100) + abs(s['N_1829_1995'] - 117)
    scoring = 'SET_A' if res['sets']['SET_A']['D'] <= res['sets']['SET_B']['D'] else 'SET_B'
    res['scoring_set'] = scoring
    # jobs: verdict configs B=2000; sensitivities B=500
    jobs = []
    for k, x in sets.items():
        jobs += [((k, 'C1'), x.year.values, 1950, 1995, 2000, False),
                 ((k, 'C2'), x.year.values, 1995, NOW, 2000, False),
                 ((k, 'NEW'), x.year.values, NOW, 2056, 2000, False)]
    sens = {'S1_cut150': subset(g, 150), 'S1_cut300': subset(g, 300), 'S3_x1.2': subset(g, s3=True),
            'S6_drop2024_26': sets['SET_A'][sets['SET_A'].year <= 2023]}
    for grp in ['mammals', 'elasmobranchs', 'bony_fish']:
        sens[f'S5_{grp}'] = subset(g, taxgrp=grp)
    # S4: resurrections counted in their revalidation year
    rs = pd.read_csv(R / 'data/manual/resurrections.csv')
    a4 = sets['SET_A'].copy()
    for _, r in rs.iterrows():
        a4.loc[a4.valid_name == r.valid_name, 'year'] = r.revalidated_year
    sens['S4_resurrections'] = a4
    for k, x in sens.items():
        T = 2023 if k == 'S6_drop2024_26' else NOW
        jobs += [((k, 'C2'), x.year.values, 1995, T, 500, False), ((k, 'NEW'), x.year.values, T, 2056, 500, False)]
        res['sets'][k] = dict(N=len(x), N_1996_2026=count(x.year, 1996, NOW), N_1829_1995=count(x.year, 1829, 1995))
    jobs += [(('S7_midyear', 'C1'), sets[scoring].year.values, 1950, 1995, 500, True),
             (('S7_midyear', 'C2'), sets[scoring].year.values, 1995, NOW, 500, True),
             (('S7_midyear', 'NEW'), sets[scoring].year.values, NOW, 2056, 500, True)]
    with Pool(6) as p:
        out = dict(p.map(job, jobs))
    res['fits'] = {f'{a}|{b}': v_ for (a, b), v_ in out.items()}
    # verdicts
    V = {}
    for k, x in sets.items():
        for c, (a, b) in {'C1': (1951, 1995), 'C2': (1996, NOW)}.items():
            obs = count(x.year, a, b)
            for mod in ['M1', 'M2']:
                f = out[(k, c)][mod]
                V[f'{k}|{c}|{mod}'] = dict(obs=obs, E=f['E_future'], PI=f['PI'],
                                           verdict='PASS' if f['PI'][0] <= obs <= f['PI'][1] else 'FAIL',
                                           direction=verdict(obs, f['PI']))
    res['V3_method'] = V
    # D6 (post-hoc, no verdict weight): M2 PI as Poisson around its own point expectation, because the
    # frozen block bootstrap breaks the trend and gives PIs that exclude the model's own point forecast
    for k_, d_ in V.items():
        if k_.endswith('M2'):
            e = d_['E']; pi = (poisson.ppf(.025, e), poisson.ppf(.975, e))
            d_['posthoc_D6_PI'] = pi; d_['posthoc_D6_direction'] = verdict(d_['obs'], pi)
            d_['frozen_PI_contains_own_E'] = bool(d_['PI'][0] <= e <= d_['PI'][1])
    s = res['sets'][scoring]
    res['C3_fidelity'] = dict(N_1829_1995=s['N_1829_1995'], m_hat_1995=out[(scoring, 'C2')]['M1']['m_hat'],
                              PASS=bool(88 <= s['N_1829_1995'] <= 146 and 5 <= out[(scoring, 'C2')]['M1']['m_hat'] <= 20))
    # published forecasts (no refit)
    th, be, n, m, t0 = 52.6, 0.013, 117, 10.2, 169
    P169, P200 = M.P(169, th, be), M.P(200, th, be)
    q = (P200 - P169) / (1 - P169)
    E_ss = (n + m) * (P200 - P169)
    pi_ss = (binom.ppf(.025, 10, q), binom.ppf(.975, 10, q))
    E_px = 31 / 5.3; pi_px = (poisson.ppf(.025, E_px), poisson.ppf(.975, E_px))
    N_obs = s['N_1996_2026']
    res['V1_published'] = {
        'P-SS': dict(E=E_ss, q=q, PI=pi_ss, N_obs=N_obs, verdict=verdict(N_obs, pi_ss)),
        'P-PAX': dict(E=E_px, PI=pi_px, N_obs=N_obs, verdict=verdict(N_obs, pi_px))}
    res['V2_totals'] = dict(N_obs=N_obs, SS_upper16_exceeded=N_obs > 16, PAX_ceiling47_exceeded=N_obs > 47)
    m1ok = V[f'{scoring}|C1|M1']['verdict'] == 'PASS' and V[f'{scoring}|C2|M1']['verdict'] == 'PASS'
    res['V4_new_forecast'] = dict(headline_model='M1' if m1ok else None,
                                  label=None if m1ok else 'the method failed its own hindcast',
                                  M1=out[(scoring, 'NEW')]['M1'], M2=out[(scoring, 'NEW')]['M2'])
    # tables
    for k, x in sets.items():
        x.sort_values(['year', 'valid_name']).to_csv(OUT / f'species_{k}.csv', index=False)
    (OUT / 'results.json').write_text(json.dumps(jsonable(res), indent=1, default=str))
    print(json.dumps(jsonable({k: res[k] for k in ['sets', 'scoring_set', 'C3_fidelity', 'V1_published', 'V2_totals', 'V3_method']}), indent=1, default=str))
    print(json.dumps(jsonable(res['V4_new_forecast']), indent=1, default=str))
