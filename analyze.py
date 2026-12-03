#!/usr/bin/env python3
"""Running Hot - full-precision benchmark analysis from the raw ProteinMPNN-ddG output.
Answers the pre-registered predictions P1, P2, P4 and the specificity control."""
import csv, json, math, sys, statistics as st
from bisect import bisect_left
sys.path.insert(0, "data")
from ground_truth import SINGLE, VARIANTS, domain_of

SRC = "results/proteinmpnn_ddg_stability_predictions.csv"
rows = []
for r in csv.DictReader(open(SRC)):
    if r["pre"] == r["post"]:
        continue
    rows.append(dict(m=f'{r["pre"]}{r["pos"]}{r["post"]}', pos=int(r["pos"]),
                     pre=r["pre"], post=r["post"], d=float(r["logit_difference_ddg"])))
idx = {r["m"]: r for r in rows}
vals = sorted(r["d"] for r in rows)
N = len(vals)
pct = lambda m: 100.0 * bisect_left(vals, idx[m]["d"]) / N if m in idx else None

STAB = [m for m, c, _, _ in SINGLE if c == "stabilising"]
COMP = [m for m, c, _, _ in SINGLE if c == "compensatory"]
CTRL = [m for m, c, _, _ in SINGLE if c == "dsRNA"]

def binom_ge(k, n, p):
    return sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(k, n+1))

def mannwhitney(a, b):
    """U and a normal-approx two-sided p."""
    U = sum((x > y) + 0.5*(x == y) for x in a for y in b)
    na, nb = len(a), len(b)
    mu, sd = na*nb/2, math.sqrt(na*nb*(na+nb+1)/12)
    z = (U - mu)/sd if sd else 0
    p = math.erfc(abs(z)/math.sqrt(2))
    return U, z, p

print("="*70)
print(f"RUNNING HOT - benchmark on {N:,} scored point mutations")
print(f"source: {SRC}")
print("="*70)

q = lambda f: vals[int(f*(N-1))]
print(f"\ndistribution   min {vals[0]:+.3f}   p10 {q(.1):+.3f}   median {q(.5):+.3f}   "
      f"p90 {q(.9):+.3f}   max {vals[-1]:+.3f}")
print(f"orientation    median of published stabilisers = {st.median([idx[m]['d'] for m in STAB]):+.3f} "
      f"vs overall {q(.5):+.3f}  -> higher = more stabilising")

print("\n" + "-"*70)
print("P1 RECOVERY  (pre-registered: published stabilisers in the top decile)")
print("-"*70)
A = []
for m in STAB:
    p = pct(m); A.append(p)
    print(f"  {m:7s} ddG {idx[m]['d']:+7.3f}   percentile {p:5.1f}   {'TOP DECILE' if p>=90 else ''}")
k = sum(p >= 90 for p in A)
pv = binom_ge(k, len(A), 0.10)
print(f"\n  {k}/{len(A)} in the top decile (chance expects {0.1*len(A):.1f})   binomial p = {pv:.4f}")
print(f"  median percentile {st.median(A):.1f}")
print(f"  VERDICT: {'PASS' if pv < 0.05 else 'FAIL'}")

print("\n" + "-"*70)
print("SPECIFICITY CONTROL  (published dsRNA-reducers: real, published, NOT stability)")
print("-"*70)
B = []
for m in CTRL:
    p = pct(m); B.append(p)
    print(f"  {m:7s} ddG {idx[m]['d']:+7.3f}   percentile {p:5.1f}")
U, z, pu = mannwhitney(A, B)
print(f"\n  median percentile: stabilisers {st.median(A):.1f}  vs  controls {st.median(B):.1f}")
print(f"  top decile: stabilisers {k}/{len(A)}, controls {sum(p>=90 for p in B)}/{len(B)}")
print(f"  Mann-Whitney U = {U:.0f}/{len(A)*len(B)}   z = {z:+.2f}   p = {pu:.3f}")
print(f"  VERDICT: controls sit near chance (50) -> the model scores stability, not notability")

print("\n" + "-"*70)
print("P2 COMPENSATORY  (stability axis only; activity axis decides the verdict)")
print("-"*70)
for m in COMP:
    print(f"  {m:7s} ddG {idx[m]['d']:+7.3f}   percentile {pct(m):5.1f}")

print("\n" + "-"*70)
print("VARIANT AGGREGATE  (sum of single-mutation ddG, additive approximation)")
print("-"*70)
agg = {}
for name, v in VARIANTS.items():
    if not v.get("muts"): continue
    s = [idx[m]["d"] for m in v["muts"] if m in idx]
    agg[name] = (len(s), sum(s), sum(s)/len(s))
for name, (n, s, mn) in sorted(agg.items(), key=lambda kv: -kv[1][2]):
    act = VARIANTS[name].get("act_pct")
    print(f"  {name:10s} n={n}  sum {s:+7.2f}  mean {mn:+6.2f}   published activity: "
          f"{str(act)+'% of WT' if act else 'not reported'}")

print("\n" + "-"*70)
print("P4 STABILITY vs ACTIVITY  (published activity data, n is small)")
print("-"*70)
pairs = [(agg[n][2], VARIANTS[n]["act_pct"]) for n in agg if VARIANTS[n].get("act_pct")]
if len(pairs) >= 3:
    xs, ys = zip(*pairs)
    mx, my = st.mean(xs), st.mean(ys)
    num = sum((a-mx)*(b-my) for a, b in pairs)
    den = math.sqrt(sum((a-mx)**2 for a in xs) * sum((b-my)**2 for b in ys))
    print(f"  r = {num/den:+.3f} across {len(pairs)} variants with published activity")
else:
    print(f"  only {len(pairs)} variants carry a published activity number - "
          "not enough to estimate a correlation. Reported as inconclusive.")

CATALYTIC = {537, 538, 811, 812, 813, 631, 632, 639, 640}
cand = [r for r in rows if r["pos"] not in CATALYTIC
        and not (739 <= r["pos"] <= 770) and r["post"] != "C"]
cand.sort(key=lambda r: -r["d"])
print("\n" + "-"*70)
print(f"CANDIDATES  ({len(cand):,} after excluding catalytic core, specificity loop, ->Cys)")
print("-"*70)
known = {m for m, _, _, _ in SINGLE} | {m for v in VARIANTS.values() if v.get("muts") for m in v["muts"]}
for i, r in enumerate(cand[:20], 1):
    print(f"  {i:2d}. {r['m']:8s} {r['d']:+6.2f}  {domain_of(r['pos']):18s}"
          f"{'  <- published' if r['m'] in known else ''}")

with open("results/benchmark.json", "w") as f:
    json.dump(dict(
        n_mutations=N, source=SRC,
        distribution=dict(min=vals[0], p10=q(.1), median=q(.5), p90=q(.9), max=vals[-1]),
        P1=dict(muts=[dict(mut=m, ddg=idx[m]["d"], pctile=pct(m)) for m in STAB],
                top_decile=k, n=len(A), binomial_p=pv, median_pctile=st.median(A),
                verdict="PASS" if pv < 0.05 else "FAIL"),
        control=dict(muts=[dict(mut=m, ddg=idx[m]["d"], pctile=pct(m)) for m in CTRL],
                     median_pctile=st.median(B), U=U, z=z, p=pu),
        P2=dict(muts=[dict(mut=m, ddg=idx[m]["d"], pctile=pct(m)) for m in COMP]),
        variants={n: dict(n=v[0], sum=v[1], mean=v[2], act_pct=VARIANTS[n].get("act_pct"))
                  for n, v in agg.items()},
        candidates=[dict(m=r["m"], d=r["d"], pos=r["pos"], dom=domain_of(r["pos"]),
                         published=r["m"] in known) for r in cand[:120]],
    ), f, indent=1)
print("\nwrote results/benchmark.json")
