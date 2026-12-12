"""Step 2: WoRMS status/authority/year for each candidate (rule I1, I2, I5, I6). Caches raw JSON."""
import pandas as pd, requests, json, re, time, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
C = R / 'data/raw/worms'; C.mkdir(parents=True, exist_ok=True)
API = 'https://www.marinespecies.org/rest'
S = requests.Session(); S.headers['User-Agent'] = 'open-science-sea-giants/1.0'

def get(url, key):
    p = C / (re.sub(r'[^A-Za-z0-9_.-]', '_', key)[:150] + '.json')
    if p.exists(): return json.loads(p.read_text())
    for i in range(4):
        r = S.get(url, timeout=60)
        if r.status_code == 204: js = None; break
        if r.ok: js = r.json(); break
        time.sleep(2 * (i + 1))
    else: raise RuntimeError(url)
    p.write_text(json.dumps(js)); time.sleep(0.3); return js

def record(name):
    js = get(f'{API}/AphiaRecordsByMatchNames?scientificnames[]={requests.utils.quote(name)}&marine_only=false', 'm_' + name)
    if not js or not js[0]: return None
    recs = js[0]
    exact = [x for x in recs if x['scientificname'] == name] or recs
    return exact[0]

def full(aid):
    return get(f'{API}/AphiaRecordByAphiaID/{aid}', f'id_{aid}')

def year(auth):
    m = re.findall(r'(1[6-9]\d\d|20[0-2]\d)', auth or '')
    return int(m[-1]) if m else None

if __name__ == '__main__':
    names = sys.argv[1:] or pd.read_csv(R / 'data/derived/candidates_db.csv').name.unique().tolist()
    out = []
    for n in names:
        r = record(n)
        if r is None: out.append(dict(name=n, worms_found=False)); continue
        v = full(r['valid_AphiaID']) if r.get('valid_AphiaID') and r['valid_AphiaID'] != r['AphiaID'] else r
        out.append(dict(name=n, worms_found=True, match_type=r.get('match_type'), status_in=r['status'],
                        aphia_valid=v['AphiaID'], valid_name=v['scientificname'], valid_status=v['status'],
                        valid_authority=v['authority'], year=year(v['authority']), isMarine=v.get('isMarine'),
                        isExtinct=v.get('isExtinct'), worms_class=v.get('class'), worms_order=v.get('order')))
    df = pd.DataFrame(out)
    if len(sys.argv) == 1: df.to_csv(R / 'data/derived/worms_match.csv', index=False)
    print(df.to_string() if len(df) < 40 else df.describe(include='all').T)
