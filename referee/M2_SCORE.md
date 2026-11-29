# Referee score of M2 v2 outputs (frozen plan, commit b75abeb)

Scored 2026-11-29 with `referee/VETTING.md` exactly as committed in 025fb29, plus the
published-verdict override and the p_low diagnostic declared in `referee/M2_PLAN_REVIEW.md`.
I did not read NOTES.md, so this is independent of the main agent's interpretation.

## Inputs

- `results/m2_candidates.csv` and `results/m2_triage.csv` at b75abeb (v2, M1_lo = 0 fallback).
- Ranks 19, 26 and 28 are already scored in `referee/REVIEW.md` (M1 top 50).
- Ranks 195 and 371 are outside the top 50. I fetched their rows on 2026-11-29 from the ARI DR3
  TAP, using the same columns and query form as REVIEW.md, into `referee/data/m2/`. I scored them with
  `python3 -I referee/score.py referee/data/m2/input.csv referee/data/m2`.

## M2 v2 Tier A ∪ B (Tier A is empty)

| M1 rank | Source | M2 v2 | Referee | Basis |
|---|---|---|---|---|
| 26 | Gaia BH1 | Tier B | **pass** | published verdict (checklist alone: fails on FLAGs) |
| 28 | Gaia BH2 | Tier B | **pass** | published verdict (checklist alone: fails on FLAGs) |
| 19 | 4467000291193143808 | Tier B | **fail, hard** | 1h M2 = 114 M☉ (implausible); 2c P = 1648 d > 1500 d for Orbital; published: not credible (El-Badry+2023a App. E) |
| 195 | 6746230029478469632 | Tier B | **fail, FLAG-only** | FLAGs in F1, F4, F5, F6. 1d: Σ(σ/X)² = 8.0e4, Thiele–Innes constants consistent with zero; 4c giant (logg 1.48) |
| 371 | 3153895060707668608 | Tier B | **fail, FLAG-only** | FLAGs in F1, F5. 1d: Σ(σ/X)² = 2.8e5; 1c GoF 11.4; 5d parallax mismatch 65%. 6a NO-DATA (needs M1 ≥ 2.77) |

- **Agreement:** 2 of 5 Tier B sources pass my checklist, and those two are the known black holes.
  Under v2.1 and v2.2 (Tier B = 19, BH1, BH2), the figure is 2 of 3.
- **The 195/371 artefact.** My check 1d independently catches what the main agent found: every
  Thiele–Innes constant is consistent with zero. The v2.1 fix removes both rows.
- **Rank 19 is the only disagreement in the M1 top 50.** The other 47 sources I failed in M1 all fail
  in M2 v2, either at Stage A or at a later cut. Both of my passes are in Tier B. M2 has no hard cut on
  implausibly large mass (my 1h) or on an orbit that isn't pinned down (my 2c). It only flags
  rank 19 (F2, F6, F8). *Contaminated:* the main agent has seen my checklist, so adding those cuts now
  would be post-hoc. I'm reporting the gap, not recommending a change.

## Hard-FAIL vs FLAG-only (declared)

- Hard FAIL: rank 19.
- FLAG-only fail: ranks 195 and 371.

## p_low diagnostic (declared)

- None of the five Tier B rows has a 1g FAIL, so there is no p_low to report for them.
- Cross-check against M2's own C1 fails:

  | Rank | M2 p_low (N = 20,000, seed 1) | Mine (N = 100,000, seed 1) |
  |---|---|---|
  | 18 | 0.0084 | 0.0083 |
  | 27 | 0 | 0.0002 |

  The two implementations agree. Rank 18 is borderline (within ±0.002 of 0.01), but it also fails
  my 1h and has a published verdict.

## On the later versions (v2.1, v2.2)

- v2 (b75abeb) is the only blind, pre-registered DR3 result. v2.1 and v2.2 were made after its
  outputs were seen. They are exploratory for DR3, and the main agent labels them that way.
- The v2.1 change (f_lo over ϖ, a0, P) fixes a real method error (f_lo > f) and is clearly logged.
- The v2.2 factor of 0.75 was chosen using S3, so S3b no longer tests M1_lo independently. Tier B did
  not change, so the tuning does not affect the shortlist. It does mean the M1_lo rule has no
  remaining independent validation in DR3.
- Freezing v2.2 before DR4 fixes the method for a forward test. It is not a blind DR3 prediction.
