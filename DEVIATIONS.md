# DEVIATIONS from FREEZE.txt (commit 6b35a9a)

Each entry: what changed, why, when (relative to seeing any outcome), and effect.

## D1. Birds and sessile/benthic taxa excluded (rule I4 implementation)
SeaLifeBase tags pelicans and an albatross (lengths are bill-to-tail or wingspan), a barrel sponge
(Xestospongia muta), a fire coral (Millepora platyphylla) and a sea cucumber (Holothuria thomasi) with
habitat values that pass I4 ("others", "reef-associated"). None is free-swimming open-water fauna, so they
are excluded by class (Aves, Demospongiae, Hydrozoa, Anthozoa, Holothuroidea). Decided while looking at
the candidate class list, before any description-year table. All 10 were described before 1996, so the
1996-2026 count is unaffected.

## D2. Eq. (3.3) of Solow & Smith read as the LARGEST m
Read literally ("the smallest m for which sum >= alpha"), eq. (3.3) always returns m = 0, because the sum
is 1 at m = 0. The bound is the largest m with P(Bin(m+n, P) <= n) >= alpha. With n = 117 and P = 0.92 this
reproduces the published upper bound of 16 exactly. Code bug found by control C0.

## D3. M1 numerics and the exact twin (found by C0, before any real data was fitted)
(a) P(t) was coded as 1 - theta/(theta+G). For very large theta that cancels to garbage, and the
optimiser exploited it. It is now G/(theta+G), which is algebraically identical.
(b) The Solow-Smith likelihood is exactly non-identifiable. For b > 0, the pairs (theta', -b) and
(theta = (1 - 1/(b theta' + 1))/b, +b) give the same conditional density of discovery times for every t,
and therefore the same likelihood and the same expected number of descriptions in ANY future window
(checked numerically to 1e-6). The two differ only in m-hat: on the beta < 0 branch, m-hat also counts
species that are never discoverable, because effort decays. Solow & Smith report the beta > 0 branch, so
every fit is mapped onto it (models.canon). Without this, about 25% of synthetic fits ran off to the
beta < 0 twin with m-hat in the hundreds.
After (a) and (b), on continuous simulated times m-hat/true = 1.06 (N 1270) and 1.03 (N 12,700): the
code is consistent.

## D4. C0 verdict, and a post-hoc sensitivity S7 (labelled post-hoc)
C0 after D2/D3: median m-hat 8.7 (bar 7-14, PASS), coverage of m_u 73.6% (bar >= 80%, FAIL). Per the
freeze, C0 is reported as FAIL on coverage. The code is fixed and shown consistent (D3), so the
remaining shortfall is a property of the published method:
(i) m_u ignores parameter uncertainty, which Solow & Smith themselves note;
(ii) whole-year times t = year - 1828 make m-hat low by about 15-20% (large-N check: 0.77-0.86 of truth
with year-rounded times, 0.96-0.98 with mid-year times).
Consequences:
- every published-style m_u carries the label "under-covers (~74% in C0)";
- the parametric-bootstrap interval for m (already frozen inside the M1 PI procedure) is also reported;
- post-hoc sensitivity S7, NOT a verdict input: M1 refitted with mid-year times t = year - 1828 - 0.5.

## D5. SMM name matching (rule I1 implementation)
WoRMS and SMM spell some of the same species differently (Aethalodelphis/Sagmatias/Lagenorhynchus,
Lobodon carcinophaga/-us, fur seals that WoRMS treats as subspecies). An explicit alias map is used.
The SMM parser also missed one-line entries with an initial in the author (G. Cuvier); fixed. Neither
changes any rule.

## D6. M2 prediction interval (post-hoc diagnostic, frozen verdict still reported)
The frozen moving-block bootstrap for M2 resamples annual increments from the whole record. That
destroys the slowdown the hyperbola is supposed to fit, so the replicate curves are close to straight
lines, with enormous asymptotes (remaining-species PI up to ~10^7). The resulting PIs do not even contain
M2's own point expectation (C1 SET_A: E = 15.4, PI 18-82). The frozen PASS/FAIL is still reported, but it
is labelled uninformative. A post-hoc Poisson interval around M2's point expectation is shown next to
it, with no verdict weight. Found on the first full run, after the 1996-2026 counts were visible, so it
is explicitly post-hoc.

## D7. Referee round 1 edits (post-hoc, no change to any frozen verdict)
Blind referee R1 returned ACCEPT_WITH_EDITS with nothing FATAL (referee/round1.md). Applied:
- The frozen window has an off-by-one. Data stop at t = T - 1828, but the likelihood uses
  t0 = T + 1 - 1828. With a consistent window, SET_B gives E = 5.98 (1951-1995) and 5.49 (1996-2026);
  frozen values 5.57 and 5.24. No verdict changes. Part of the "whole-year bias" attributed in D4(ii) is
  this window error, not the published method.
- Weak identifiability beyond the exact twin, the SET_B C1 PASS being borderline, the fragility of the
  Paxton-rate verdict (a strict open-water count of ~9 is CONSISTENT), the habitat caveat on SET_B, and
  the 300 cm sensitivity being CONSISTENT are now stated in the README.
- Hand-assigned set_b flags: Mobula yarae = True (pelagic manta); Echinorhinus roinee = False (habitat
  unknown, assigned from its congener E. brucus, bathydemersal). The S5 group subsets are drawn from
  SET_A. Both facts are now stated.
- Release hygiene: the Solow & Smith full text and the SMM HTML/TXT are not redistributed. Derived
  tables carrying FishBase/SLB values are licensed CC-BY-NC-4.0, not CC-BY-4.0, because of the source
  terms. Code is MIT and text CC-BY-4.0.
- Prior art: Link 2003 and Bebber et al. 2007 added, and Paxton's own "most likely cetaceans" prediction
  is quoted.
