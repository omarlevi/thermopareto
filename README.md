# Running Hot

**Engineering T7 RNA polymerase along the stability–activity Pareto front.**

Built in 17 hours for the Vecura × DKU iGEM BioInnovation Hackathon, 3–4 December 2026.
Track: Foundational Synthetic & Molecular Biology.

---

## The problem

In vitro transcription with T7 RNA polymerase makes every mRNA vaccine and mRNA therapeutic. It has two
defects that turn out to be the same defect:

- **It produces garbage.** Double-stranded RNA by-product reaches one third to one half of total RNA. It
  triggers TLR and PKR, cuts translation, and has to be stripped out by reverse-phase HPLC.
- **It needs the cold.** Wild-type T7 RNAP has a T<sub>m</sub> of 40–44 °C.

Running the reaction hot suppresses the dsRNA by-product — transcribing at 50 °C with a stabilised variant
drops dsRNA below 20% of wild type at 37 °C. So one enzyme improvement buys a cleaner product *and* a
reaction that tolerates heat. The enzyme is the bottleneck for both.

## The gap

People have been stabilising T7 RNAP for a decade and keep hitting the same wall. Across 54 published
single-point mutants, thermal stability and activity anticorrelate at **r ≈ −0.6**; stabilising mutations
cost about 30% of activity on average. The best computational variant, T7T+, bought 15 °C and gave up 41%
of its activity.

But two mutations — `Q744R` and `H772R` — are *compensatory*: they restore activity when combined with
stabilisers. The trade-off is a tendency, not a law. Nobody has searched for the exceptions systematically,
because it needs a stability predictor and an enzyme-kinetics predictor applied to the same variants.

## What we did

Scored **all 16,378 point mutations** of T7 RNAP for stability, then tested the method against published
ground truth *before* making any new prediction.

### Pre-registered predictions

Written down before any scoring was run:

| | Prediction | Verdict |
|---|---|---|
| **P1** | Published stabilisers rank in the top decile of all 16,378 | **Pass** — 3/5, binomial p = 0.0086 |
| **P2** | The activity axis flags `Q744R` / `H772R` as activity-preserving | Partial |
| **P3** | We rank V7abcd (90% activity) above T7T+ (59%) | Pending kinetics |
| **P4** | We reproduce the published stability/activity anticorrelation | See below |

### Headline result

| Group | Median percentile | Interpretation |
|---|---|---|
| Published stabilisers (n=5) | **95.4** | strongly enriched |
| Published dsRNA-reducers (n=10) | **51.6** | at chance — correct |
| Compensatory (n=2) | 90.8 | high on stability too |

The dsRNA mutations are the **specificity control**: equally real, equally published, but not stability
mutations. The model leaves them at chance. It is detecting stability, not notability.

### The two misses are informative

- `N433T` scores in the bottom 5% yet is published as stabilising. Its effect is on the **CTD–NTD
  interface** — a quaternary contact a single-chain folding model cannot see.
- `S633P` puts a proline in the O-helix, locally destabilising by every rule the model knows, but
  experimentally helpful.

Both failures have mechanisms, and both mark the boundary of what this tool can be trusted for.

### On the kinetics axis

CatPred returns k<sub>cat</sub> for wild-type T7 RNAP + ATP as 0.95 s⁻¹ with **SD_total = 1.125 log₁₀
units** — a 68% interval spanning ~13× in each direction — and `SD_epistemic` (1.06) dominates
`SD_aleatoric` (0.38), meaning the target is outside its training distribution. A single stabilising
mutation costs ~30% activity, which is 0.155 log₁₀ units: roughly **7× smaller than the model's own error
bar**. We report this as a finding, not a failure.

## Pipeline

| Stage | Tool (on Vecura) | Output |
|---|---|---|
| Saturation stability scan | ProteinMPNN-ddG, `v_48_020`, seed 42 | ΔΔG for 16,378 mutations, 31.5 s, 4,167 tokens |
| Kinetics | CatPred (kcat, Km, Ki + uncertainty) | activity axis |
| Cross-check | DLKcat, TemStaPro | independent architectures |

## Inputs

- **Structure:** PDB [1QLN](https://www.rcsb.org/structure/1QLN), chain A — transcribing initiation
  complex. 862 of 883 residues resolved, one gap at 56–71.
- **Sequence:** UniProt [P00573](https://www.uniprot.org/uniprotkb/P00573), 883 aa.
- **Numbering validated:** all 27 published mutations checked against both the structure and the sequence.
  26 of 27 match exactly in both; the exception, `A70Q`, sits in the disordered loop.

## Repo layout

```
viewer.html              self-contained results viewer (open it in any browser)
build_viewer.py          generates viewer.html from the result files
analyze.py               benchmark + Pareto analysis
data/ground_truth.py     published mutations and variants, with provenance
data/make_variants.py    builds variant sequences from the wild type
results/                 scan output, benchmark verdicts, candidate shortlist
structures/              1QLN and alternatives; prepared chain-A file
docs/                    game plan and pitch notes (PDF)
```

## Honest limitations

- **No wet-lab validation.** Everything here is a prediction.
- One run at `N Repeats = 20` failed to finish, so these numbers come from a **single-repeat** run, which
  is noisier than an averaged one.
- ProteinMPNN-ddG estimates *folding* stability from a single chain. It cannot see quaternary contacts,
  which is exactly why it misses `N433T`.
- The dsRNA story is drawn from the literature, not measured here.

**What would change our mind:** express the top three in BL21, run a thermal-shift assay against wild type
and V7abcd as controls, then IVT at 37 / 45 / 50 °C with a dsRNA immunoblot. If the predicted stabilisers
do not shift T<sub>m</sub>, the method is wrong.

## Sources

- Hermans P, Serikova Y, Castillo J, Rooman M, Pucci F. *Engineering T7 RNA Polymerase for High-Purity
  In Vitro Transcription.* [arXiv:2607.18468](https://arxiv.org/html/2607.18468v1) (2026) — trade-off,
  variant table, compensatory mutations, dsRNA data.
- *Computational redesign of a thermostable T7 RNA polymerase* (T7T+).
  [PubMed 41804789](https://pubmed.ncbi.nlm.nih.gov/41804789/)
- Dudek & Pudžiuvelytė et al. *TemStaPro.*
  [Bioinformatics 40(4), 2024](https://academic.oup.com/bioinformatics/article/40/4/btae157/7632735)
- Boorla VS, Maranas CD. *CatPred.*
  [Nature Communications 16, 2025](https://www.nature.com/articles/s41467-025-57215-9)
- StaB-ddG. [Predicting mutational effects on protein binding from folding energy](https://arxiv.org/pdf/2507.05502), ICML 2025.

---

## Result: the activity axis fails, and we can say by how much

After the stability scan we ran **CatPred** on wild type plus eight variants (2,265 s of compute) to put
turnover numbers beside the stability scores. It cannot resolve single mutations on this target.

| Sequence | muts | k<sub>cat</sub> vs WT (log₁₀) | ± SD | Published activity |
|---|---|---|---|---|
| Wild type | — | +0.000 | ±1.13 | baseline |
| V7abcd | 7 | +0.024 | ±0.97 | 90% of WT |
| M5 | 5 | −0.056 | ±1.08 | ~100% of WT |
| M30 | 6 | +0.134 | ±0.98 | — |
| `Q744R` | 1 | −0.003 | ±1.13 | compensatory |
| `H772R` | 1 | +0.000 | ±1.13 | compensatory |
| `S430P` | 1 | −0.106 | ±1.21 | stabiliser |
| `N433T` | 1 | +0.108 | ±1.02 | stabiliser |
| `A535M` | 1 | +0.099 | ±0.97 | novel, near catalytic D537 |

**The entire spread across all nine sequences is 0.241 log₁₀ units. The mean error bar on a single
prediction is 1.061.** Every difference we are trying to read is **4.4× smaller than the noise on the
measurement reading it.**

- **P2 fails.** The two published activity-restoring mutations land at −0.003 and 0.000 against wild type.
  CatPred cannot separate them from wild type at all.
- **P3 fails.** V7abcd (90% of WT) is predicted *above* wild type; M5 (~100%) *below*. Reality is the
  reverse. The gap is ~13× smaller than the error bar, so it is noise — which is the point: the ranking
  carries no information.
- **The model says so itself.** For every sequence `SD_epistemic` (1.06) dominates `SD_aleatoric` (0.38).
  That is CatPred reporting that T7 RNA polymerase lies outside its training distribution.

### What this means for the method

The Pareto idea needs two working axes. We validated one and falsified the other, on the same target, in
one night, with pre-registered tests.

The stability axis is usable now. The activity axis is not, because no public sequence-based kinetics
model has single-mutation resolution on an 883-residue phage polymerase it has never seen. **So our
shortlist is honestly a stability shortlist, not a Pareto front.** Claiming otherwise would require an
activity number we have shown we do not have.

The next move is not a better ranking. It is 16 thermal-shift assays, which would cost less than the
compute we just spent.

## The app

`app/` contains a native SwiftUI iOS app showing the benchmark, the figure, an interactive Cα trace of
T7 RNAP with the predicted hotspots, and the candidate list. Build and run it with:

```
cd app
xcrun swiftc -sdk $(xcrun --sdk iphonesimulator --show-sdk-path) \
  -target arm64-apple-ios17.0-simulator -O -whole-module-optimization \
  -o RunningHot.app/RunningHot Sources/Data.swift Sources/App.swift
xcrun simctl install booted RunningHot.app && xcrun simctl launch booted edu.dukekunshan.runninghot
```

`viewer.html` is the same content as a single self-contained web page, which is what the judges get a
link to.

---

## Independent confirmation: a second method agrees

One model can be lucky. So the whole benchmark was run again through a method sharing nothing with the
first: **TemStaPro**, a protein language model reading sequence, where ProteinMPNN-ddG reads 3D structure.
Different inputs, different training data, different failure modes. Run on a second Vecura account in
parallel, since the platform allows one job at a time.

| Group | Above wild type | p | Reading |
|---|---|---|---|
| Published thermostable variants | 4/4 | 0.0625 | all four, in order |
| Published single stabilisers | 4/5 | 0.1875 | same miss as the structure model |
| **Combined stability mutations** | **8/9** | **0.0195** | **significant** |
| dsRNA controls | 5/10 | 0.623 | exactly chance, as it should be |
| Our candidates | 15/20 | — | 15 backed by both methods |

Note TemStaPro's *binary classifier* is useless here — it calls all 42 sequences `<40 °C`, wild type and
published thermostable variants alike. The signal is in the raw scores, and we say so rather than quoting
a threshold the model never crosses.

### The shared failure

`N433T` is the one published stabiliser **both** methods miss — bottom 5% on structure, below wild type on
sequence. Its published mechanism is the **CTD–NTD interface**, a contact between two domains.

A single-chain folding model cannot see a quaternary contact. Neither can a sequence model. Two unrelated
methods fail for one shared, explainable reason. That is a named structural blind spot, not a vague caveat.

## Summary of all four predictions

| | Prediction | Verdict |
|---|---|---|
| **P1** | Published stabilisers in the top decile of 16,378 | **Pass** — 3/5, p = 0.0086; confirmed independently at 8/9, p = 0.0195 |
| **P2** | Activity axis flags `Q744R`/`H772R` as activity-preserving | **Fail** — differ from wild type by −0.003 and 0.000 against an SD of 1.13 |
| **P3** | Rank V7abcd above the lower-activity variant | **Fail** — order is wrong, and the gap is within noise |
| **P4** | Reproduce the stability–activity anticorrelation | **Inconclusive** — only two variants carry published activity numbers |

One axis validated twice. One axis falsified with a number. That is the result.
