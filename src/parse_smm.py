"""Parse the SMM Committee on Taxonomy list (HTML fetched 2026-12-12, 'updated April 2026') to species+authority."""
import re, csv, html, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
t = (R / 'data/raw/smm/smm_list.html').read_text(encoding='utf8', errors='ignore')
t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
t = html.unescape(re.sub(r'<[^>]+>', '\n', t)); t = re.sub(r'\n\s*\n+', '\n', t)
(R / 'data/raw/smm/smm_list.txt').write_text(t)
L = t.split('\n'); out = {}
for i, l in enumerate(L[:-1]):
    m = re.fullmatch(r'([A-Z][a-z]+ [a-z]+)\s*', l)          # name on its own line, authority on the next
    m2 = re.match(r'([A-Z][a-z]+ [a-z]+) (\(?[A-Z].*?(1[6-9]\d\d|20[0-2]\d)\)?)\.', l)  # one-line entry
    if m:
        a = L[i + 1].strip(); y = re.search(r'(1[6-9]\d\d|20[0-2]\d)\)?\.', a)
        if y and len(a) < 200: out.setdefault(m.group(1), (a.split('. ')[0], int(y.group(1)), i))
    elif m2 and i < 600:
        out.setdefault(m2.group(1), (m2.group(2), int(m2.group(3)), i))
with open(R / 'data/raw/smm/smm_species.csv', 'w') as f:
    w = csv.writer(f); w.writerow(['name', 'authority', 'year', 'line'])
    for k, v in out.items(): w.writerow((k,) + v)
print(len(out))
