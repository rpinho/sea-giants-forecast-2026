# Referee report: "How many giant sea animals are still undescribed? Scoring the 1998 forecast, 30 years on"

Referee: blind, independent. Audit date 2026-12-12. All of the referee's scripts and outputs are in `_referee_audit/`. The scripts are `counts.py`, `dp.py`, `miss.py`, `look.py`, `my_ss.py`, `boot_check.py`, `c0_check.py`, `c0_cov.py` and `robust.py`; their outputs are in `_referee_audit/out/`.

## 1. Executive assessment

The package tests a well-known but never-scored forecast against 30 years of new data. The work is careful and transparent, and its core result reproduces.

**What I reproduced:**
- The FishBase/SeaLifeBase v25.04 tables re-downloaded with matching SHA-256.
- The pipeline from candidates to the derived tables reproduces byte for byte (`build_candidates`, `worms_match` from cache, `parse_smm`, `build_set`).
- All set counts match.
- My own implementation of the Solow–Smith likelihood gives the bundle's M1 fits to every reported digit.
- The "twin" non-identifiability (D3b) is exact. I derived it analytically.
- The scored expectation for Solow & Smith (3.40; interval 1–6) is correctly derived from the published parameters.

**What holds up and what doesn't:**
- The headline "14 new >2 m species against an expected 3.4 (Solow & Smith): ABOVE" is robust. It survives:
  - every reasonable change of convention or interval I tried;
  - dropping the marginal species;
  - removing pre-1996 database errors.
- "Fails its own 1995 hindcast" (M1, C2) is robust for SET_B: the 97.5% upper limit is 9–11 across four interval constructions, against 14 observed.
- The "ABOVE Paxton's rate" verdict is fragile. It needs N ≥ 12, and three of the 14 species are marginal: 208 cm, 215 cm, and a 261 cm whip-tailed stingray whose disc is only 90 cm wide.
- Several README sentences overstate or misreport the results files:
  - "by a factor of 2 to 3 in every case";
  - "undercount holds at … 300 cm";
  - "15 species dropped".
- The sensitivity table silently switches to SET_A.
- The C0 control contains an off-by-one between the simulated and fitted windows. Part of the "whole-year times bias" that D4 blames on the published method comes from this.
- Release hygiene needs work:
  - a copyrighted full-text paper (© Royal Society) is redistributed;
  - FishBase-derived tables (CC-BY-NC) are labelled CC-BY-4.0;
  - there is no LICENSE file.

None of these overturns the main finding. All can be fixed with edits and do not need new analysis.

## 2. Detailed audit

### (a) Pre-registration and deviations

**Commit order** (`git log`):
- `6b35a9a` at 13:04: FREEZE.txt, SHA file and .gitignore only.
- `f42ac50` at 13:20: candidates, WoRMS/SMM join, models, C0, D1–D5.
- `e10f451` at 13:22: fish post-1995 table and analysis scripts, not yet run.
- `98d5dad` at 13:30: final run, D6.

So the freeze does precede every outcome file in git. The timestamps are self-asserted, and the README says so honestly. The whole project took 26 minutes of commits, so git gives no protection against "seen before freeze" beyond the author's word.

**Deviation labelling:**
- **D1** (birds, sponges, corals, holothurian excluded). It says it was made "before any description-year table". However, the same commit `f42ac50` contains `species_all.csv` (with years) and `notes/verify_fish_post1996.md`, so the order inside that commit cannot be checked. It is harmless: all 10 species are pre-1996, and the exclusion is obviously correct under "free-swimming open-water fauna". Labelled correctly.
- **D2** (eq. 3.3 read as the largest m). Correct; see (c).
- **D3** (stable P(t); twin canonicalisation). Correct; see (c). These are bug and maths fixes, not choices tuned to the outcome.
- **D4** (C0 FAIL reported; the lane continues; S7 post hoc).
  - The freeze said a C0 failure "stops the lane until the code is fixed". Continuing after a coverage FAIL is a judgement call. It is disclosed, and coverage stays below 80% even after my correction (78%), so the FAIL is a property of m_u.
  - Its explanation (ii) is partly wrong; see (c).
  - S7 is correctly labelled post hoc.
- **D5** (SMM aliases; parser fix). Implementation only. It affects pre-1996 mammal counts, not the post-1995 list.
- **D6** (M2 interval). Correctly labelled post hoc. The frozen PASS verdict is still printed, with an honest "uninformative" label.

**Could any deviation have been tuned to the outcome?** None of D1–D6 changes the 1996–2026 count. D2 and D3 are forced by mathematics. D6 cuts against the author's interest: it makes the M2 verdict ABOVE, but only post hoc and without verdict weight. I see no evidence of outcome tuning.

**Undocumented deviations:**
1. The `set_b` flag for the two lag-sweep species was assigned by hand: *Mobula yarae* True; *Echinorhinus roinee* False, "by congener". This is reasonable, but it is not in DEVIATIONS.md.
2. The S1, S3, S4 and S6 sensitivities run on SET_A, not on the scoring set. The freeze does not specify which set to use, but the README table does not say.

### (b) Published forecasts

- **Paxton 1998.** The abstract at Cambridge Core, which I checked, says "a maximum of some 47 species awaiting formal scientific description and an approximate current rate of description of one new species every 5·3 years", from a "maximum likelihood fit of a hyperbola", over 1830–1995. This is described correctly.
  - Omitted, and worth adding for fairness: Paxton also wrote that "any imminent species descriptions are most likely to be cetaceans". The package's own S5 result (7 of 14 are cetaceans) confirms that qualitative prediction.
- **Solow & Smith 2005.** I checked the PMC full text. θ̂ = 52.6, β̂ = 0.013, n = 117, 100 species before 1828, t0 = 169, P̂(t0) = 0.92, m̂ = 10.2, upper bound 16. All are described correctly.
- **Scored expectation.**
  - From the published parameters: P(169) = 0.9212 and P(200) = 0.9479. So E = (117 + 10.2)(P(200) − P(169)) = 3.403, and q = 0.3397.
  - The Binomial(10, q) interval is 1–6. Reproduced.
  - Caveat: with m fixed at 10, any count above 10 is impossible. The interval is conditional on the published point estimate. Using m = 16 instead still gives a 97.5% limit of 9 < 14, so the verdict is robust.
- **Paxton-rate expectation.** 31/5.3 = 5.85, Poisson interval 2–11. Reproduced; P(N ≥ 14) = 0.003.
  - Reading a "current rate" as a constant forecast is generous to Paxton, because his own hyperbola implies a declining rate. That makes this a conservative test.
  - But the verdict needs N ≥ 12; see (d) and (g) for why that is fragile.

### (c) Model code

**Likelihood.** `models.py` implements eqs. (2.7), (2.8) and (3.1) correctly. My independent implementation (profile over β, then joint Nelder–Mead) reproduces θ, β, m̂ and E for:
- SET_A C1, C2 and NEW;
- SET_B C1, C2 and NEW;
- for example, SET_B through 1995: m̂ = 24.14, E = 5.24. SET_B through 2026: m̂ = 69.09, E = 6.02.

**Twin (D3b): correct.** Write x = e^{−bt} and c = bθ′ + 1. Then:
- P_{θ′,−b}(t) = (1 − x)/(c − x);
- P_{θ,b}(t) = (1 − x)/(1 − (1 − bθ)x).

With bθ = 1 − 1/c, it follows that P_{θ′,−b}(t) = P_{θ,b}(t)/c for all t. So p/P(t0) is identical, and the conditional likelihood is identical. Consequences:
- m̂_twin = m̂ + n(c − 1)/P(t0), and the expected future count (n + m)ΔP is identical.
- The twin exists exactly when β̂θ̂ < 1.
- I checked numerically: the ratio is 0.3162 at every t.

This applies to the published fit itself (βθ = 0.684). Its twin is (θ = 166.4, β = −0.013, m̂ = 285): the same likelihood as "10 left". This is a genuine and important point.

**Is canonicalising to β > 0 legitimate?** Yes, as a convention, provided it is stated as an untestable assumption (every species is eventually discoverable). The README does essentially say this. Two further points:
1. The profile likelihood in β is therefore symmetric about 0 wherever the twin exists. For SET_B through 1995, log L differs by only 0.02 between β = ±0.0067 and β = 0. So m̂ (24 versus 141 on the twin) is essentially unidentified by the data, not only by the symmetry. The C3 FAIL (m̂ = 24, bar 5–20) is robust across conventions (I got 24, 28 and 35), but m̂ itself should be described as weakly identified.
2. Many fits report β = 9.9999e−11. These are optima at β ≈ 0 mapped through `canon` at the 1e−10 switch in `G`. I confirmed the true optimum is β = 0 (constant effort). It is not a bug, but the README should say that the "now" fits imply no growth in effort.

**Eq. (3.3) (D2): correct.** The sum is P(Bin(m + n, P) ≤ n). It equals 1 at m = 0 and decreases with m. Read literally ("smallest m with sum ≥ α"), it returns 0. "Largest m with sum ≥ α" gives 16 for both P = 0.92 and P = 0.9212. Reproduced.

**C0: partly flawed.**
- The simulation draws continuous times, rounds them up to integer years, and keeps `ceil(t) < t0`. That is a window of (0, t0 − 1]. But the fit uses P(t0), so the estimand is "left at t0", while the truth is computed as "left at t0 − 1".
- The same off-by-one appears in the real-data convention t0 = T + 1 − 1828, because data years ≤ T correspond to continuous t ≤ T − 1828. It also appears in S7 (mid-year times with t0 still T + 1 − 1828).
- My large-N runs (N = 12,700, three replicates) give m̂/truth of:
  - 0.83–0.90 as coded;
  - 0.88–0.95 with t0 corrected;
  - 0.95–1.04 with t0 corrected and mid-year times.
- So roughly a third to a half of the "15–20% low because of whole-year times" (D4 ii) is the package's own window error, not a property of the published method.
- With the correct window, median m̂ is 9.5–10.3, and coverage is 75–78% (300 runs). So the C0 FAIL on coverage stands, and D4(i) is right.
- Effect on the real hindcasts is small: SET_B C2 E = 5.24 becomes 5.49 with corrected t0, or 5.58 mid-year. The verdicts do not change.

### (d) The species count

**Reproduction.** SET_B has 14 species dated 1996–2026; SET_A has 16. Hand verification (supported by a research sub-agent, using WoRMS, SMM April 2026, FishBase, Zenodo/Plazi treatments and the original papers where open):

- **Seven cetaceans:** *M. perrini*, *B. omurai*, *O. heinsohni*, *S. sahulensis*, *B. minimus*, *B. ricei*, *M. eueu*. These are exactly the seven SMM-valid species with authority years ≥ 1996. *O. heinsohni* at 2.7 m rests on secondary sources (SLB Ref. 78832 and HMW), but even the female maximum (2.3 m) exceeds 2 m. All are sound.
- **Mola tecta** (242 cm TL, original description), **Mobula yarae** (holotype 248 cm DW, accepted in WoRMS 2025), **Rhynchorhina mauritaniensis** (224 cm TL, original), **Glyphis garricki** (251 cm TL), **Rhynchobatus springeri** (215 cm TL, original) and **R. palpebratus** (262 cm TL, secondary): sound. R. springeri is marginal.
- **Ginglymostoma unami** (208 cm, from the type series): accepted in WoRMS and the Catalog of Fishes, with no published synonymisation found. Marginal.
- **Fontitrygon colarensis**: 261 cm TL, but about 90 cm disc width. It passes the frozen rule ("whatever its length type"), but only through the whip tail. It is also an estuarine, bottom-living stingray.
- **Echinorhinus roinee** (SET_A only): its maximum is asserted, not measured (types 87–124 cm). It is correctly flagged as fragile.

**Habitat validity of SET_B.** SET_B is "pelagic" only because FishBase labels say so. *F. colarensis*, *R. springeri* and *R. mauritaniensis* are tagged "pelagic-neritic", *G. garricki* "pelagic-oceanic", and *G. unami* "benthopelagic". In reality these are coastal, bottom-associated rays, a river shark and a nurse shark. The frozen rule was applied mechanically and consistently, so this is not an error. But calling SET_B "Paxton-like" or "open water" should carry this caveat. On a strict ecological reading, the 1996–2026 open-water count is about 9: 7 cetaceans, *Mola tecta* and *Mobula yarae*.

**Missed species.** I searched FishBase and SLB for every species with an authority year ≥ 1996 and length ≥ 150 cm, regardless of filters, and checked by hand a long list of the usual suspects:
- *Sphyrna gilberti*, *Lampris* spp. 2018, *Glaucostegus younholeei*, *Himantura tutul*/*australis*/*leoparda*, *Pastinachus*, *Aetobatus narutobiei*, *Squatina*, *Strophidon*;
- *Asperoteuthis*, *Magnapinna*;
- *Chrysaora achlyos*, *Tiburonia*, *Drymonema*;
- pinnipeds, sirenians and sea snakes.

I found no clearly qualifying species that was missed. The only open cases are definitional:
- whiprays whose total length, but not disc width, might exceed 2 m. This is the same TL-over-DW logic that admits *F. colarensis*, so the rule cuts both ways and the database does not record those TLs;
- scyphozoans with oral arms over 2 m but bells under 2 m.

**Wrongly included:** none under the frozen rules. *F. colarensis* and *E. roinee* are the weakest.

**Exclusions:**
- The three ten-fold FishBase errors are confirmed (*Coelorinchus shcherbachevi* about 46 cm; *Bythaelurus tenuicephalus* 29 cm; *Ateleopus edentatus* 44 cm SL).
- *Tursiops australis* is correctly excluded: it is not on the SMM list.
- *Orcinus ater* and *O. rectipinnus*: the README's reason ("SMM lists them only as subspecies") is true but incomplete. Both are Cope 1869 names, so under rule I7 they would be revalidations with an old year even if SMM accepted them. The README should say so.

**Original-year rule.** Applied consistently:
- *Mobula alfredi* stays at 1868, *M. hotaula* at 1963, *T. erebennus* at 1865 and *S. guianensis* at 1864, all counted only in S4.
- *F. colarensis* keeps 2004 under a later genus.
- *Mola tecta* keeps 2017, its online date.

**Asymmetric checking (important caveat).** Post-1995 species were hand-checked, which removed three spurious "giants". Pre-1996 species were not. I found clear database errors still in the pre-1996 record:
- *Mirapinna esau*, a 5 cm hairyfish listed at 237 cm SL. It is in SET_B, 1956, so it is one of the "14 in 1951–1995".
- *Apristurus gibbosus*, 41 cm listed as 410 cm (SET_A, 1985).
- *Seriolella caerulea*, about 65 cm SL listed as 256 cm (SET_B).
- Doubtful: *Mustelus manazo* 220, *Mobula hypostoma* 230 DW, *Benthodesmus tenuis* 230 SL, *Bathyraja hesperafricana* 342 (SET_A, 1995), *Pseudotolithus senegallus* 230.

Removing four doubtful SET_B entries:
- C1 observed falls from 14 to 13;
- C2 gives E = 4.87 with PI 1–9.5 against 14 observed, so the FAIL gets stronger;
- "SET_B gained 14 species in 1951–1995" becomes 13.

The direction of the asymmetry inflates the pre-1996 record. That makes the post-1995 excess conservative, not exaggerated.

### (e) Counts re-derived from the CSVs

| Set | N | ≤1828 | 1829–1995 | 1951–1995 | 1996–2026 | D |
|---|---|---|---|---|---|---|
| SET_A | 319 | 125 | 178 | 22 | 16 | 86 |
| SET_B | 204 | 85 | 105 | 14 | 14 | 27 |

These match `results.json`. The scoring-set rule (smaller D) uses only pre-1996 data and picks SET_B. It is applied correctly and is not close.

### (f) Hindcasts, new forecast and M2

**M1 point values.** My refits match exactly:

| Set | Window | E | m̂ |
|---|---|---|---|
| SET_B | C1 | 5.57 | 9.06 |
| SET_B | C2 | 5.24 | 24.1 |
| SET_A | C1 | 7.25 | 11.16 |
| SET_A | C2 | 8.43 | 72.8 |
| SET_B | NEW | 6.02 | 69.1 |
| SET_A | NEW | 7.62 | 78.7 |

**Intervals.** I compared the bundle's bootstrap (B = 400) with three alternatives:
- (i) Binomial(m̂, q);
- (ii) a refit-predictive Poisson;
- (iii) the future simulated directly from the truth.

| Case | Observed | Upper limits | Verdict |
|---|---|---|---|
| SET_B C2 | 14 | 9–11 | FAIL in all four |
| SET_A C2 | 16 | 14–15 | FAIL in all four, marginal |
| SET_A C1 | 22 | 10–16.5 | FAIL in all four |
| SET_B C1 | 14 | 8–14 | Monte Carlo and method dependent |

For SET_B C1, the bundle's own code gives an upper limit of 14 with B = 2000, but 12.5 with B = 300 (seed 3) and 14 with B = 400 (seed 1). So "PASS (at the edge)" should read "borderline; Monte Carlo dependent".

**M2 and D6.** I reproduce the M2 fits: SET_B C2 a = 155.2, b = 80.2, remaining 50.3, E = 5.61. The D6 criticism is right:
- resampling annual increments in blocks across the whole 1829–T record removes the decelerating trend;
- the frozen intervals exclude their own point expectations in three of four cases (for example SET_A C1: E = 15.4, PI 18–82);
- remaining-species intervals reach 10⁷.

The post-hoc Poisson interval ignores parameter uncertainty, and the README says it has no verdict weight. Correct handling.

**Withholding the headline forecast.** V4 is applied as frozen: M1 failed C2 on SET_B, so there is no headline number, and the label is attached. The README text "Read these as a floor, not a forecast" is an interpretive addition but a fair one. It should also note that every "now" fit has β = 0 (no effort growth), and that m̂ around 69 is weakly identified (see (c)).

### (g) Headline claims

- **"14 new giants vs 3.4 expected (Solow & Smith): ABOVE"** — supported and robust.
- **"vs 5.8 (Paxton rate): ABOVE"** — supported under the frozen rule, but fragile:
  - it needs ≥ 12, and three species are marginal (208 cm, 215 cm, and the whip-tail at 261 cm);
  - at a 300 cm cut only 5 species qualify;
  - on a strict open-water reading the count is about 9, which is CONSISTENT.
  - The README should state this sensitivity next to the verdict.
- **"Not above the totals 16 / 47"** — correct.
  - "Nearly as many turned up as the upper bound allowed for, ever" is rhetorically fine.
  - Strictly, though, the S&S total applies to Paxton's set (C3 FAIL), and the m̂ twin issue makes "16" itself non-unique.
- **"Method fails its own 1995 hindcast"** — supported for M1 on both sets (C2). But:
  - M1 C1 passes for SET_B (borderline) and fails for SET_A;
  - the sentence "In every case the models predicted too few descriptions, by a factor of 2 to 3" is false. M2 under-predicted by only 1.3–1.4× in C1, and M1 by 1.9× in SET_A C2.
- **"Mostly cetaceans"** — supported: 7 observed against 0.9 expected, versus 8 against 4.7 for elasmobranchs. Note that the S5 subsets are drawn from SET_A, which the README does not say. And, as noted, Paxton himself predicted this.
- **Sensitivity paragraph** — "the undercount holds at the 200 and 300 cm cuts but not at 150 cm" is wrong for 300 cm: 5 observed against PI 0–8 is CONSISTENT. The excess is concentrated in 2–3 m animals, which is exactly where the marginal and habitat-questionable species sit. This deserves a sentence.
- **C3 fidelity failure** — reported prominently and correctly scoped: the C2 refit does not depend on it. Adequate. I would add that SET_B differs from Paxton's record in the period before 1828 (85 vs 100) as well as in m̂.

### (h) Prior art and novelty

- Paxton's abstract was checked directly. A sub-agent web search (results summarised and spot-checked) found no existing systematic post-1996 scoring of Paxton's 47 / 5.3 years or of Solow & Smith's 10 / 16. The closest items are:
  - an informal "eight new large marine species in about 20 years" in Australian Geographic (2011);
  - Naish's blog summaries (2009, 2011);
  - Woodley et al. (pinnipeds 2008/9; 2011, J. Sci. Explor.), which cite but do not score.
- The novelty claim for the scoring is fair. The README cites Woodley et al. 2008; it could also cite Bebber et al. 2007 (Proc R Soc B), which criticises discovery-curve estimators.
- **Identifiability.** No publication of the β-sign twin was found. It is closely anticipated in spirit by Link (2003, Biometrics 59:1123), which shows population size is not identifiable under heterogeneous detection, and by known instability in Jelinski–Moranda N estimation. The coverage shortfall of m_u was acknowledged by Solow & Smith themselves. The README should cite Link 2003 and present the twin as a specific instance of a known class of problem, not a wholly new phenomenon.

### (i) README numbers against the results files

All numbers in the tables match `results.json` and the CSVs. The headline, hindcast, new-forecast and sensitivity tables, C0 (8.7, 73.6%) and C3 (105, 24) are all correct.

Text errors:
1. "The 15 species dropped from the post-1995 list … are in the same CSV". The CSV has 25 rows; 16 are counted in SET_A and 14 in SET_B. So 9 are dropped (11 relative to SET_B), not 15.
2. "by a factor of 2 to 3" in every case: false (see (g)).
3. "undercount holds at … 300 cm": false (see (g)).
4. The sensitivity table does not say that S1, S3, S4, S5 and S6 use SET_A while S7 uses SET_B.
5. "SET_B gained 14 species in … 1951–1995" includes *Mirapinna esau* (a database error), so it is 13.

### (j) Release hygiene

- **Secrets and paths.** No secrets or local paths in tracked files. Commit metadata contains the author's name and a GitHub noreply address, which is normal attribution. `data/raw/papers/ss2005.html` contains a PMC session CSRF token, which is harmless but junk.
- **Copyright: must fix.** `data/raw/papers/ss2005.html` is the full text of Solow & Smith 2005, "© 2005 The Royal Society". It is not openly licensed, so redistributing it is not permitted. Remove it and cite the DOI or PMCID.
  - `data/raw/smm/smm_list.html` and `.txt` (the SMM web page) are also redistributed with no licence. Keep only the derived `smm_species.csv` plus the URL and fetch date, or confirm the SMM terms.
- **Licence conflict.** `data/derived/*.csv` and `results/species_SET_*.csv` carry FishBase/SLB fields (maxlen, ltype, MaxLengthRef, DemersPelag). These are CC-BY-NC, so they cannot be released under CC-BY-4.0. Either:
  - license the derived data CC-BY-NC-4.0; or
  - strip the FishBase-derived columns and ship only a script that rebuilds them.

  WoRMS-derived content (CC-BY-4.0) is fine with attribution. Cite WoRMS, FishBase, SeaLifeBase and SMM in the formats they request.
- **No LICENSE file.** "Code MIT" is asserted but no LICENSE file exists. Add LICENSE files.
- **Downloaded data location.** `src/fetch_data.sh` writes into `data/raw/fb|slb`, which is gitignored, so this is fine. I note I had to run it inside the bundle tree.
- **Figure** (`figures/fig1_description_curve.png`): consistent with the results. The "New since 1996" list in it should match the corrected text.

## 3. Required fixes

1. **NON-FATAL (mandatory before release).** Remove the copyrighted Solow & Smith full text (`data/raw/papers/ss2005.html`). Remove the SMM HTML/TXT or document permission.
2. **NON-FATAL (mandatory before release).** Fix the licensing: derived tables containing FishBase/SLB values cannot be CC-BY-4.0. Re-license them CC-BY-NC-4.0 or remove those columns. Add LICENSE files for code and text, and add attribution and citation lines for FishBase, SeaLifeBase, WoRMS and SMM.
3. **NON-FATAL.** Correct the README text errors:
   - "15 species dropped" should be 9 (or 11 relative to SET_B);
   - "factor of 2 to 3 in every case" should be 1.3–3×;
   - "undercount holds at 300 cm" is false; at 300 cm 5 are observed against 0–8 expected, so the result is CONSISTENT;
   - label which set each sensitivity row uses;
   - SET_B 1951–1995 contains *Mirapinna esau* (a database error).
4. **NON-FATAL.** Add a fragility statement next to the Paxton-rate verdict:
   - ABOVE needs ≥ 12 of 14, and three are marginal;
   - SET_B's "pelagic" status for several new elasmobranchs rests on dubious FishBase habitat labels;
   - a strict open-water reading gives about 9, which is CONSISTENT with Paxton's rate and still ABOVE Solow & Smith.
5. **NON-FATAL.** Fix or disclose the off-by-one between the simulated or observed window (t ≤ T − 1828) and t0 = T + 1 − 1828, in C0, the bootstrap and S7. Revise D4(ii): part of the "whole-year bias" is this window error. The verdicts do not change: SET_B C2 E goes from 5.24 to 5.49.
6. **NON-FATAL.** State that m̂ is weakly identified beyond the exact twin. For SET_B through 1995, the profile log-likelihood is flat to 0.02 across β ∈ [−0.007, 0.007], with m̂ from 24 to 141. Also state that all "now" fits have β̂ = 0. Mention that the published S&S fit itself has a twin with m̂ ≈ 285.
7. **NON-FATAL.** Describe SET_B C1 as "borderline / Monte Carlo dependent" rather than PASS, and report the Monte Carlo spread of the interval end-points.
8. **NON-FATAL.** Add Paxton's own "most likely cetaceans" prediction (the result vindicates it). Cite Link 2003 and Bebber et al. 2007 under prior art. Note that *Orcinus ater* and *O. rectipinnus* are 1869 names, so they would be revalidations regardless of SMM status.
9. **NON-FATAL.** Record the hand-assigned `set_b` flags for *M. yarae* and *E. roinee*, and the SET_A basis of S5, in DEVIATIONS.md.
10. **NON-FATAL (recommended).** Add a sensitivity that removes the identified pre-1996 database errors (*Mirapinna esau*, *Apristurus gibbosus*, *Seriolella caerulea*, and the doubtful others). My run: SET_B C2 E = 4.87, PI 1–9.5, 14 observed, so still FAIL.

No FATAL issues: the main claims are reproducible and survive every robustness check I ran. The overstatements are confined to secondary sentences, and the hygiene problems can be fixed before release.

VERDICT: ACCEPT_WITH_EDITS
