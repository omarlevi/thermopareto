"""Published T7 RNA polymerase variants with measured effects.
Primary source: Hermans P, Serikova Y, Castillo J, Rooman M, Pucci F,
'Engineering T7 RNA Polymerase for High-Purity In Vitro Transcription', arXiv:2607.18468 (2026).
Secondary: M30 directed-evolution paper (Syst Microbiol Biomanuf 2025, doi 10.1007/s43393-025-00370-3);
T7T+ computational redesign (Protein Engineering 2025/26, PMID 41804789).

conf: 'A' = quoted verbatim from the source text; 'B' = from a model-extracted summary of
the same paper, not verified against the verbatim text. Treat B as provisional.
"""

# Single point mutations with an individually described effect.
SINGLE = [
    # mut,     class,        effect_note,                                           conf
    ("S430P", "stabilising", "strengthens CTD-NTD interactions",                     "B"),
    ("N433T", "stabilising", "strengthens CTD-NTD interactions",                     "B"),
    ("F849I", "stabilising", "acts within the CTD",                                  "B"),
    ("F880Y", "stabilising", "acts within the CTD",                                  "B"),
    ("S633P", "stabilising", "O-helix; may kink it",                                 "B"),
    ("Q744R", "compensatory","restores activity when combined with stabilisers",     "B"),
    ("H772R", "compensatory","restores activity when combined with stabilisers",     "B"),
    ("G47A",  "dsRNA",       "~20% better 3'-end homogeneity, 30% lower IFN-beta",    "B"),
    ("G47W",  "dsRNA",       "much less full-length dsRNA; weakens promoter binding", "B"),
    ("P266L", "dsRNA",       "fewer 4-7nt abortives, slightly more 9-11nt",           "B"),
    ("G753A", "dsRNA",       "~82% dsRNA reduction, more fragmentation",              "B"),
    ("A390N", "dsRNA",       ">80% dsRNA reduction, comparable yield",                "B"),
    ("A390W", "dsRNA",       ">80% dsRNA reduction, comparable yield",                "B"),
    ("N433D", "dsRNA",       ">80% dsRNA reduction, comparable yield",                "B"),
    ("G436A", "dsRNA",       ">80% dsRNA reduction, comparable yield",                "B"),
    ("R632Q", "dsRNA",       ">80% dsRNA reduction, comparable yield",                "B"),
    ("Q649L", "dsRNA",       ">80% dsRNA reduction, comparable yield",                "B"),
]

# Characterised multi-mutation variants. act_pct = % of WT specific activity (None if not reported).
VARIANTS = {
    "M5":      dict(muts=["S430P","N433T","S633P","F849I","F880Y"],
                    stab="much improved at 50C", act_pct=100, act_note="comparable to WT at 37C",
                    dTm=None, conf="B"),
    "M5_G788A":dict(muts=["S430P","N433T","S633P","F849I","F880Y","G788A"],
                    stab="stable at 45C; IVT at 50C", act_pct=None, act_note="yield maintained at 50C",
                    dTm=None, conf="B"),
    "V7abcd":  dict(muts=["S430P","C510R","Q744R","S767G","Q786L","F849I","F880Y"],
                    stab="+10C half-life temperature", act_pct=90, act_note="~90% WT specific activity at 41C",
                    dTm=10.0, conf="B"),
    "M30":     dict(muts=["S43E","S397W","S430P","S633P","Q744R","Q786M"],
                    stab="Tm +8.5C", act_pct=None, act_note="~10x catalytic efficiency at 37C; ~10x less dsRNA",
                    dTm=8.5, conf="B"),
    "T7T_plus":dict(muts=None, n_muts=30,
                    stab="T50 54.9C (half-inactivation, not Tm)", act_pct=59,
                    act_note="59% of WT activity at 37C", dTm=None, conf="B"),
    "best_Tm": dict(muts=None, n_muts=14,
                    stab="Tm 55.7C", act_pct=None, act_note="~60x activity at 52C vs WT",
                    dTm=None, conf="B"),
}

WT = dict(length=883, Tm_range=(40,44), note="activity at 45C ~10x lower than at 37C")

# Domain map (residue ranges), verbatim from the review.
DOMAINS = [
    (1,312,"NTD"), (313,883,"CTD"), (28,71,"C-helix"), (72,150,"promoter-binding"),
    (151,190,"H-subdomain"), (191,250,"promoter-binding"), (251,296,"C-linker"),
    (330,410,"thumb"), (411,448,"palm"), (532,540,"palm"), (541,738,"fingers"),
    (739,770,"specificity-loop"), (771,787,"fingers"), (788,838,"palm"),
]

def domain_of(pos):
    hits = [n for lo,hi,n in DOMAINS if lo <= pos <= hi and n not in ("NTD","CTD")]
    return hits[-1] if hits else ("NTD" if pos <= 312 else "CTD")

if __name__ == "__main__":
    import csv, collections
    rows = []
    for mut, cls, note, conf in SINGLE:
        pos = int(mut[1:-1])
        rows.append(dict(mutation=mut, wt=mut[0], pos=pos, mt=mut[-1],
                         domain=domain_of(pos), eff_class=cls, effect=note, conf=conf))
    with open("data/ground_truth_singles.csv","w",newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    print(f"{len(rows)} single mutations with published effects\n")
    by = collections.Counter(r["eff_class"] for r in rows)
    for k,v in by.items(): print(f"  {k:13s} {v}")
    print("\nby domain:")
    for k,v in sorted(collections.Counter(r['domain'] for r in rows).items()):
        print(f"  {k:18s} {v}")
    print("\nvariants:")
    for n,v in VARIANTS.items():
        m = v.get("muts"); n_m = len(m) if m else v.get("n_muts")
        print(f"  {n:10s} {n_m:2d} muts  act={str(v['act_pct']):4s}%  {v['stab']}")
    allm = sorted({m for v in VARIANTS.values() if v.get("muts") for m in v["muts"]})
    print(f"\nunion of mutations across named variants ({len(allm)}): {' '.join(allm)}")
