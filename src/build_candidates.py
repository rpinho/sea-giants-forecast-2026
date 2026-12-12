"""Step 1: candidate species from FishBase/SLB v25.04 by FREEZE rules I2-I4 (size, marine, habitat).
Size cut here is the loosest sensitivity (>150 cm, or >125 cm for SL/FL/ML/DL so the x1.2 rule S3 is
covered); the exact cuts are applied later. Output: data/derived/candidates_db.csv"""
import pandas as pd, numpy as np, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
EXCL_LT = {'COLD', 'SHL', 'ShL', 'ShH', 'SHH', 'H'}
COLONIAL_ORDERS = {'Siphonophorae', 'Pyrosomatida', 'Pyrosomida'}
SLB_NOT_OPEN = {'benthic', 'sessile', 'Sessile', 'host', 'epiphytic'}
FB_ALL = {'pelagic', 'pelagic-neritic', 'pelagic-oceanic', 'bathypelagic', 'benthopelagic', 'demersal',
          'reef-associated', 'bathydemersal'}
PEL = {'pelagic', 'pelagic-neritic', 'pelagic-oceanic', 'bathypelagic', 'benthopelagic', 'epipelagic'}
SHORT_TYPES = {'SL', 'FL', 'ML', 'DL'}

rows = []
for db in ['fb', 'slb']:
    s = pd.read_parquet(R / f'data/raw/{db}/species.parquet')
    f = pd.read_parquet(R / f'data/raw/{db}/families.parquet')
    cols = ['FamCode', 'Family', 'Order', 'Class'] + (['Phylum'] if db == 'slb' else [])
    s = s.merge(f[cols], on='FamCode', how='left')
    s = s[s.Saltwater == 1]
    lm = pd.to_numeric(s.Length, errors='coerce'); lf = pd.to_numeric(s.LengthFemale, errors='coerce')
    use_f = lf.fillna(-1) > lm.fillna(-1)
    s = s.assign(maxlen_cm=np.where(use_f, lf, lm), ltype=np.where(use_f, s.LTypeMaxF, s.LTypeMaxM),
                 len_from=np.where(use_f, 'female', 'male'))
    s = s[s.maxlen_cm.notna()]
    s = s[~s.ltype.isin(EXCL_LT)]
    s = s[~s.Order.isin(COLONIAL_ORDERS)]
    loose = (s.maxlen_cm > 150) | (s.ltype.isin(SHORT_TYPES) & (s.maxlen_cm * 1.2 > 150))
    s = s[loose]
    if db == 'fb':
        s = s[s.DemersPelag.isin(FB_ALL)]
        s = s.assign(set_b=s.DemersPelag.isin(PEL), Phylum='Chordata')
    else:
        is_tet = s.Class.isin(['Mammalia', 'Reptilia'])
        s = s[is_tet | ~s.DemersPelag.isin(SLB_NOT_OPEN)]
        s = s.assign(set_b=is_tet | s.DemersPelag.isin(PEL))
    s = s.assign(src=db, name=s.Genus + ' ' + s.Species)
    rows.append(s[['src', 'SpecCode', 'name', 'Author', 'Phylum', 'Class', 'Order', 'Family', 'DemersPelag',
                   'Fresh', 'Brack', 'Saltwater', 'maxlen_cm', 'ltype', 'len_from', 'MaxLengthRef', 'set_b']])
out = pd.concat(rows)
(R / 'data/derived').mkdir(parents=True, exist_ok=True)
out.to_csv(R / 'data/derived/candidates_db.csv', index=False)
print(out.shape); print(out.groupby(['src', 'Class']).size().sort_values(ascending=False).head(30))
