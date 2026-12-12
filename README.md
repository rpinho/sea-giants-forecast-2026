# How many giant sea animals are still undescribed? Scoring the 1998 forecast, 30 years on

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25134223.svg)](https://doi.org/10.5281/zenodo.25134223)

Status: **candidate result, failed-validation.** Controls C0 (coverage of the published upper bound) and C3 (fidelity to Paxton's record) failed, and the method failed its own 1995 hindcast (C2), so the frozen rule withholds a headline new forecast. One blind AI referee round: ACCEPT_WITH_EDITS, nothing fatal. Those edits are applied here.

![Description curve](figures/fig1_description_curve.png)

## Question

Paxton (1998) gathered the description years of large (>2 m) open-water marine animals and extrapolated the curve to estimate how many were still unknown to science. Solow & Smith (2005) refitted his record with a proper likelihood and got "around 10, with an upper 0.95 confidence bound of around 16". Paxton's own figure was higher: "a maximum of some 47", with about one new species every 5.3 years. He also said the next ones would most likely be cetaceans. The two numbers are often mixed up, and the "about ten" that gets quoted is Solow & Smith's.

I asked three things:
1. How many such animals were formally described from 1996 to 2026, and how does that compare with both forecasts?
2. Does the description-curve method pass its own hindcasts?
3. What does it say now?

## Data

- **Size and habitat:** FishBase and SeaLifeBase v25.04 (rfishbase parquet mirror at huggingface.co/datasets/cboettig/fishbase), SHA-256 in `data/SHA256_fishbase.txt`. The raw parquet files are not in this repo; `src/fetch_data.sh` downloads them.
- **Validity and description year:** WoRMS REST API, queried 2026-12-12. Every response is cached in `data/raw/worms/`.
- **Marine mammal validity:** Society for Marine Mammalogy Committee on Taxonomy list, April 2026 version, in `data/raw/smm/`.
- **Hand checks:** every species dated 1996 or later was checked against its original description and a cited maximum size (`data/manual/post1995_verified.csv`, notes in `notes/`). Twelve SMM species that SeaLifeBase lacks got literature lengths (`data/manual/mammal_lengths.csv`).

## Method (frozen before analysis)

[FREEZE.txt](FREEZE.txt) was committed before any species list or curve existed (commit `6b35a9a`). Every later change is in [DEVIATIONS.md](DEVIATIONS.md). The git timestamps are local and self-asserted.

**The species set.** Paxton's own list is not public, so I rebuilt it from today's databases:
- marine (diadromous included), accepted in WoRMS, and on the SMM list for mammals;
- free-swimming;
- reported maximum length or disc width over 200 cm.

That gives two pre-declared sets:
- **SET_A**: all free-swimming fish, including bottom-living ones. 319 species.
- **SET_B**: fish limited to pelagic, bathypelagic and benthopelagic species. 204 species.

The set used to score the published forecasts was chosen by a frozen rule that looks only at pre-1996 data: whichever set is closer to Paxton's record (100 species described by 1828, 117 in 1829–1995). SET_B won: 85 and 105, against SET_A's 125 and 178.

**Counting rule.** A species counts in the year of its original description (the WoRMS authority year). A name described long ago and revalidated after 1995 keeps its old year; those revalidations are counted only in sensitivity S4.

**Models.**
- **M1** is Solow & Smith's model exactly as published: a non-stationary Poisson discovery process, exponential mixing over species, effort growing as exp(βt), maximum likelihood. Its prediction intervals come from a parametric bootstrap with 2,000 replicates.
- **M2** is a Paxton-style rectangular hyperbola fitted to the cumulative count.

**Controls.**
- C0: M1 recovers known answers on synthetic data.
- C1: hindcast, fit through 1950, predict 1951–1995.
- C2: hindcast, fit through 1995, predict 1996–2026.
- C3: the rebuilt set resembles Paxton's.

## Results

### 1. Thirty years of new giants: 14, more than either forecast allowed for

In the Paxton-like set (SET_B), **14 verified new species over 2 m were described in 1996–2026**:

| Year | Species | Max size | What it is |
|---|---|---|---|
| 2002 | *Mesoplodon perrini* | 4.4 m | Perrin's beaked whale |
| 2003 | *Balaenoptera omurai* | 11.5 m | Omura's whale |
| 2004 | *Fontitrygon colarensis* | 2.6 m TL | Colares stingray |
| 2005 | *Orcaella heinsohni* | 2.7 m | Australian snubfin dolphin |
| 2008 | *Glyphis garricki* | 2.5 m | Northern river shark |
| 2010 | *Rhynchobatus springeri* | 2.15 m | Broadnose wedgefish |
| 2014 | *Sousa sahulensis* | 2.7 m | Australian humpback dolphin |
| 2015 | *Ginglymostoma unami* | 2.1 m | Pacific nurse shark |
| 2016 | *Rhynchorhina mauritaniensis* | 2.2 m | False shark ray |
| 2017 | *Mola tecta* | 2.4 m | Hoodwinker sunfish |
| 2019 | *Berardius minimus* | 6.9 m | Sato's beaked whale |
| 2021 | *Balaenoptera ricei* | 12.7 m | Rice's whale |
| 2021 | *Mesoplodon eueu* | 5.3 m | Ramari's beaked whale |
| 2025 | *Mobula yarae* | 2.5 m DW (holotype) | Atlantic manta |

The sources for each one are in `data/manual/post1995_verified.csv`. The broader SET_A adds *Rhynchobatus palpebratus* (2008) and *Echinorhinus roinee* (2026), for 16. *E. roinee* is fragile: the 300 cm figure is the authors' stated maximum, and the largest measured specimen is 1.2 m.

SET_B is "open water" only by FishBase's habitat labels. *F. colarensis*, *R. springeri*, *R. mauritaniensis*, *G. garricki* and *G. unami* are tagged pelagic or benthopelagic, but in life they are coastal, bottom-associated rays and sharks (one is a river shark). On a strict ecological reading of "open water", the 1996–2026 count is about 9: the 7 cetaceans, *Mola tecta* and *Mobula yarae*.

Against the published forecasts:

| Forecast (made on 1828–1995 data) | Expected new descriptions 1996–2026 | 95% interval | Observed | Verdict |
|---|---|---|---|---|
| Solow & Smith 2005 (published parameters) | 3.4 | 1–6 | 14 | **ABOVE** |
| Paxton 1998 (one per 5.3 years) | 5.8 | 2–11 | 14 | **ABOVE** (fragile) |

The Solow & Smith verdict is robust. ABOVE holds for any count of 7 or more, including the strict count of about 9. The Paxton-rate verdict is fragile. ABOVE needs at least 12 of the 14, three of them are marginal (208 cm, 215 cm, and a stingray at 261 cm total length whose disc is about 90 cm wide), and the strict count of about 9 is CONSISTENT with Paxton's rate.

Totals (V2): 14 is still under Solow & Smith's upper bound of 16 for all species that remained, and under Paxton's 47. So neither total has been exceeded yet. Their forecast said that within 30 years 3 of the roughly 10 would turn up. Instead, nearly as many turned up as the upper bound allowed for, ever. Two caveats: that bound applies to Paxton's set, not ours (C3), and the twin described under Controls means "16" is not unique.

Description has not slowed. SET_B gained 14 species in the 45 years 1951–1995 and 14 in the 31 years 1996–2026. The pre-1996 sizes were not hand-checked, and the referee found database errors there too: for example, *Mirapinna esau*, a 5 cm hairyfish listed at 237 cm, is one of the 14 in 1951–1995. Without such entries the earlier figure is about 13, so the contrast gets slightly stronger.

The post-1995 species that were checked and dropped, and why, are in the same CSV: nine rows with include = 0 or a verified size of 200 cm or less. Three of them are 10× errors in FishBase: a 46 cm grenadier entered as 460 cm, a 29 cm catshark entered as 300 cm, and a fish whose 440 mm was entered as 440 cm. *Tursiops australis* is out because SMM does not accept it. *Orcinus ater* and *O. rectipinnus* (2024) are out on two counts. SMM lists them only as subspecies, and both are Cope 1869 names, so they would be revalidations with an old year anyway.

### 2. The method fails its own 1995 hindcast

| Set | Hindcast | Observed | M1 (Solow–Smith) expected, 95% PI | M1 | M2 (hyperbola) expected | M2 frozen PI |
|---|---|---|---|---|---|---|
| SET_B | 1951–1995 | 14 | 5.6 (1–14) | PASS, borderline (upper limit 12.5–14 depending on the Monte Carlo seed) | 10.7 | PASS* |
| SET_B | 1996–2026 | 14 | 5.2 (1–10) | **FAIL (above)** | 5.6 | PASS* |
| SET_A | 1951–1995 | 22 | 7.2 (2–16) | **FAIL (above)** | 15.4 | PASS* |
| SET_A | 1996–2026 | 16 | 8.4 (2–14) | **FAIL (above)** | 7.7 | PASS* |

\* **The frozen M2 interval is broken.** Its block bootstrap scrambles the time order and gives intervals that do not even contain M2's own point forecast (DEVIATIONS D6). Its PASS verdicts carry no information. A post-hoc Poisson interval around M2's point forecast, which has no verdict weight, gives ABOVE for 1996–2026 in both sets.

Every point forecast was too low: by 1.3–1.4× for M2 in 1951–1995, by 1.9× (SET_A) and 2.7× (SET_B) for M1 in 1996–2026, and by 3× for M1 on SET_A in 1951–1995. The referee checked four interval constructions, and the SET_B 1996–2026 FAIL holds in all of them (upper limits 9–11 against 14 observed).

By group (S5, subsets of SET_A), refitted through 1995: marine mammals had 0.9 expected (0–3) and **7 observed**; elasmobranchs 4.7 expected (0–9) and 8 observed; large bony fish 1.1 expected (0–3) and 1 observed (*Mola tecta*). Most of the miss is whales and dolphins, as Paxton himself expected in 1998.

### 3. New forecast: withheld as a headline, shown with its failure label

The frozen rule (V4) gives a headline number only if M1 passes both hindcasts. It failed C2, so these numbers carry the label **"the method failed its own hindcast"**:

| Fit through 2026 | Still undescribed | Expected new descriptions 2027–2056 |
|---|---|---|
| M1, SET_B | m-hat 69 (bootstrap 5–112; published-style upper bound 88, which under-covers) | 6.0 (95% PI 1–11) |
| M1, SET_A | m-hat 79 (bootstrap 9–106) | 7.6 (2–13) |
| M2, SET_B | about 50 | 4.7 |
| M2, SET_A | about 61 | 6.3 |

Read these as a floor, not a forecast. The same models predicted 3–8 for 1996–2026, and 14–16 arrived. The data no longer support "about ten left". Fitted to today's record, the same method puts the number in the tens, with a very wide interval.

m-hat is weakly identified. All the fits through 2026 land at β = 0 (no growth in effort). On SET_B through 1995, the profile likelihood is flat to within 0.02 across β from −0.007 to 0.007, while m-hat runs from 24 to 141. The expected counts for the next 30 years are much more stable than m-hat.

### Sensitivity runs (M1, no verdicts; all are variants of SET_A except S7, which uses SET_B)

| Run | Species | New 1996–2026 | M1 expected 1996–2026 (through 1995) | M1 m-hat now |
|---|---|---|---|---|
| S1 >150 cm | 553 | 21 | 16.3 (7–24) | 140 |
| S1 >300 cm | 147 | 5 | 4.1 (0–8) | 39 |
| S3 SL/FL ×1.2 | 336 | 16 | 9.3 (3–15) | 86 |
| S4 revalidations counted | 319 | 20 | 8.1 (2–13) | 85 |
| S6 drop 2024–26 | 317 | 14 (to 2023) | 7.7 (2–13) | 77 |
| S7 mid-year times (post hoc) | 204 | 14 | 5.3 (1–10) | 67 |

The undercount is clearest at 200 cm. At 300 cm, 5 were observed against 0–8 expected, which is CONSISTENT. At 150 cm, 21 were observed against 7–24, also CONSISTENT. So the excess is concentrated in animals of 2–3 m, which is also where the marginal and habitat-questionable species sit. The S1-150 run counts post-1995 species only among hand-checked ones. The referee also ran a check removing four doubtful pre-1996 SET_B entries: expected 1996–2026 drops to 4.9 (PI 1–9.5), so the FAIL is stronger.

## Controls

- **C0, synthetic recovery: FAIL.** Median m-hat was 8.7 against a truth of 10 (PASS). The published-style upper bound covered the truth in only 73.6% of runs, against a bar of 80% (FAIL).
  - Getting C0 to run correctly exposed three problems with the published method, all in DEVIATIONS D2–D4:
    - Eq. (3.3) only works if "smallest m" is read as "largest m". Read that way, it reproduces their bound of 16 exactly.
    - **The likelihood has an exact twin.** Every fit with β > 0 and βθ < 1 has a partner with β < 0 that fits identically and forecasts the same number of future descriptions in any window. Its m-hat, however, includes species that can never be found. I report the β > 0 branch, as Solow & Smith did.
    - With whole-year description times, m-hat comes out 15–20% low.
  - The code itself is consistent: with continuous times, m-hat/truth is 1.03 at N = 12,700.
  - The frozen time convention has an off-by-one, found by the referee. The data stop at t = T − 1828, but the likelihood window ends at t0 = T + 1 − 1828. Part of the "whole-year bias" in D4 is this window error. With a consistent window, SET_B gives E = 5.98 for 1951–1995 (frozen 5.57) and 5.49 for 1996–2026 (frozen 5.24). No verdict changes.
  - The twin is a specific case of a known class of problem: Link (2003) showed that population size is not identifiable under heterogeneous detection.
- **C1 / C2:** as tabulated above.
- **C3, fidelity to Paxton's record: FAIL.** SET_B has 105 species described in 1829–1995 (bar 88–146, PASS), and 85 before 1828 against Paxton's 100. But M1 through 1995 gives m-hat 24 (bar 5–20). So the rebuilt set is not Paxton's set, and the comparison with the published numbers carries that caveat. The scoring against M1 refitted on our own set (C2) does not depend on it.

## What this does not show

- That the 14 were "unknown". Several were split off animals people had already seen and lumped with something else: the Atlantic manta from *M. birostris*, the Australian snubfin from the Irrawaddy dolphin, Ramari's beaked whale from True's beaked whale, and the Pacific nurse shark from *G. cirratum* (sources in `notes/`). Description is not discovery. I did not classify all 14 this way, because it was not pre-registered.
- That the numbers match Paxton's record exactly. His list is unpublished. Databases, taxonomy and size records have all changed since 1998, and pre-1996 sizes in FishBase were not hand-checked (the 10× errors found after 1995 suggest some earlier ones exist too).
- Anything about sea serpents or cryptids.

## Reproduce

```bash
bash src/fetch_data.sh
python -m venv .venv && .venv/bin/pip install pandas pyarrow scipy numpy matplotlib requests
.venv/bin/python src/build_candidates.py
.venv/bin/python src/worms_match.py
.venv/bin/python src/parse_smm.py && .venv/bin/python src/build_set.py
.venv/bin/python src/control_c0.py
.venv/bin/python src/run_analysis.py
.venv/bin/python src/figures.py
```

`worms_match.py` uses the cached WoRMS responses when they are present. `fetch_data.sh` re-downloads the SMM list, which changes over time; the parsed April 2026 version is in `data/raw/smm/smm_species.csv`, so skip `parse_smm.py` to reproduce exactly.

## References

- Paxton, C.G.M. (1998). A cumulative species description curve for large open water marine animals. *J. Mar. Biol. Assoc. UK* 78:1389–1391. doi:10.1017/S0025315400044611
- Solow, A.R. & Smith, W.K. (2005). On estimating the number of species from the discovery record. *Proc. R. Soc. B* 272:285–287. doi:10.1098/rspb.2004.2955
- Woodley, M.A., Naish, D. & Shanahan, H.P. (2008). How many extant pinniped species remain to be described? *Historical Biology* 20. doi:10.1080/08912960902830210
- Raynal, M. (2001) and Paxton, C.G.M. (2001), on cetacean and large-animal discovery rates. Not read: no public copy was found.
- Link, W.A. (2003). Nonidentifiability of population size from capture-recapture data with heterogeneous detection probabilities. *Biometrics* 59:1123–1130.
- Bebber, D.P. et al. (2007). Predicting unknown species numbers using discovery curves. *Proc. R. Soc. B* 274:1651–1658.

No earlier scoring of Paxton's or Solow & Smith's forecast against post-1996 descriptions was found by me or by the referee.

Licence:
- Code: MIT ([LICENSE-CODE](LICENSE-CODE)).
- Text and figures: CC-BY-4.0.
- Derived species tables (`data/derived/`, `data/manual/`, `results/*.csv`): CC-BY-NC-4.0, because they contain FishBase and SeaLifeBase values, which are CC-BY-NC ([LICENSE](LICENSE)). The Zenodo record therefore carries CC-BY-NC-4.0.

Data sources, with thanks:
- Froese, R. & Pauly, D. (eds) FishBase, version 04/2025, www.fishbase.org.
- Palomares, M.L.D. & Pauly, D. (eds) SeaLifeBase, version 04/2025, www.sealifebase.org.
- WoRMS Editorial Board, World Register of Marine Species, www.marinespecies.org, doi:10.14284/170, accessed 2026-12-12.
- Committee on Taxonomy (2026), List of marine mammal species and subspecies, Society for Marine Mammalogy, April 2026.

The published papers and the SMM web page are not redistributed. Only the species names and authorities parsed from the SMM list are included. AI disclosure: the analysis, code and text were produced with AI agents (Claude) under a pre-registered protocol, and checked by a blind AI referee.
