"""Step 3: species set per FREEZE I1-I7 (+ DEVIATIONS D1). Output data/derived/species_all.csv with flags
for each size cut and set; one row per accepted WoRMS species."""
import pandas as pd, numpy as np, pathlib, json
R = pathlib.Path(__file__).resolve().parents[1]
c = pd.read_csv(R / 'data/derived/candidates_db.csv')
w = pd.read_csv(R / 'data/derived/worms_match.csv')
smm = pd.read_csv(R / 'data/raw/smm/smm_species.csv')
d = c.merge(w, on='name', how='left')

# D1: non-free-swimming or non-"marine fauna" classes mislabelled as open-water in SLB
D1_EXCL_CLASS = {'Aves', 'Demospongiae', 'Hydrozoa', 'Anthozoa', 'Holothuroidea'}
d['excl'] = ''
d.loc[d.Class.isin(D1_EXCL_CLASS) | d.worms_class.isin(D1_EXCL_CLASS), 'excl'] = 'D1 non-free-swimming/bird'
d.loc[d.valid_status != 'accepted', 'excl'] += ';I1 not accepted in WoRMS'
d.loc[d.isMarine != 1, 'excl'] += ';I2 not marine in WoRMS'
d.loc[d.isExtinct == 1, 'excl'] += ';I5 extinct flag (check)'
mam = (d.Class == 'Mammalia') | (d.worms_class == 'Mammalia')
# WoRMS vs SMM name forms for the same species (implementation of I1, not a rule change)
SMM_ALIAS = {'Arctocephalus australis forsteri': 'Arctocephalus forsteri',
             'Arctocephalus philippii townsendi': 'Arctocephalus townsendi',
             'Lagenorhynchus obscurus': 'Aethalodelphis obscurus', 'Sagmatias obliquidens': 'Aethalodelphis obliquidens',
             'Sagmatias australis': 'Cephalorhynchus australis', 'Lobodon carcinophagus': 'Lobodon carcinophaga'}
d['smm_name'] = d.valid_name.map(SMM_ALIAS).fillna(d.valid_name)
d.loc[mam & d.name.isin(smm.name), 'smm_name'] = d.name
d.loc[mam & ~d.smm_name.isin(smm.name), 'excl'] += ';I1 mammal not on SMM list'
d.loc[mam & d.Order.isin(['Carnivora']) & d.valid_name.isin(['Ursus maritimus', 'Enhydra lutris']), 'excl'] += ';I4 polar bear/otter'
d['excl'] = d.excl.str.lstrip(';')

# collapse synonyms: one row per valid name, keep the largest length (sources listed)
d = d.sort_values('maxlen_cm', ascending=False)
g = d.groupby('valid_name', as_index=False).agg(
    year=('year', 'first'), authority=('valid_authority', 'first'), aphia=('aphia_valid', 'first'),
    group_class=('worms_class', 'first'), order=('worms_order', 'first'), maxlen_cm=('maxlen_cm', 'first'),
    ltype=('ltype', 'first'), db_names=('name', lambda x: '|'.join(x)), src=('src', 'first'),
    MaxLengthRef=('MaxLengthRef', 'first'), DemersPelag=('DemersPelag', 'first'), set_b=('set_b', 'max'),
    excl=('excl', lambda x: '' if (x == '').any() else x.iloc[0]))
g['group_class'] = g.group_class.fillna('Reptilia/other')
SHORT = {'SL', 'FL', 'ML', 'DL', 'SVL', 'CL'}
g['major_cm_s3'] = np.where(g.ltype.isin(SHORT), g.maxlen_cm * 1.2, g.maxlen_cm)
g['in_200'] = g.maxlen_cm > 200
g['in_150'] = g.maxlen_cm > 150
g['in_300'] = g.maxlen_cm > 300
g['in_s3'] = g.major_cm_s3 > 200
g['ok'] = g.excl == ''
def taxgrp(r):
    if r.group_class == 'Mammalia': return 'mammals'
    if r.group_class in ('Elasmobranchii', 'Holocephali'): return 'elasmobranchs'
    if r.group_class in ('Actinopteri', 'Actinopterygii', 'Teleostei', 'Chondrostei', 'Sarcopterygii', 'Coelacanthi', 'Myxini', 'Petromyzonti'): return 'bony_fish'
    if r.group_class in ('Reptilia', 'Testudines', 'Reptilia/other'): return 'reptiles'
    return 'invertebrates'
g['taxgrp'] = g.apply(taxgrp, axis=1)
g.to_csv(R / 'data/derived/species_all.csv', index=False)
# SMM species with no SLB length in the candidates (need literature length)
missing = smm[~smm.name.isin(g.valid_name)]
missing.to_csv(R / 'data/derived/smm_not_in_candidates.csv', index=False)
print('rows', len(g), 'ok', g.ok.sum(), 'ok&>200', (g.ok & g.in_200).sum())
print(g[g.ok & g.in_200].taxgrp.value_counts())
print('excluded reasons:', g[~g.ok].excl.value_counts().to_dict())
print('SMM species not in candidates:', len(missing))
