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
