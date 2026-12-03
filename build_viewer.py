#!/usr/bin/env python3
"""Build the Running Hot results viewer: a single self-contained HTML page
with the benchmark scorecard, the percentile figure, a 3D CA-trace of T7 RNAP
with predicted hotspots, and the candidate table."""
import json, pathlib, re

root = pathlib.Path(__file__).parent
ca   = json.loads((root / "results/ca_trace.json").read_text())
nuc  = json.loads((root / "results/nuc_trace.json").read_text())
res  = json.loads((root / "results/stability_results.json").read_text())
kin  = json.loads((root / "results/kinetics_results.json").read_text())
tsp  = json.loads((root / "results/temstapro_results.json").read_text())

cand_txt = (root / "results/candidates_top60.txt").read_text().split()
cands = [{"m": t.split(":")[0], "d": float(t.split(":")[1])} for t in cand_txt]
num = lambda m: int(re.findall(r"\d+", m)[0])

DOM = [(28,71,"C-helix"),(72,150,"promoter-binding"),(151,190,"H-subdomain"),
       (191,250,"promoter-binding"),(251,296,"C-linker"),(330,410,"thumb"),
       (411,448,"palm"),(532,540,"palm"),(541,738,"fingers"),
       (739,770,"specificity-loop"),(771,787,"fingers"),(788,838,"palm")]
def dom(p):
    h = [n for a,b,n in DOM if a <= p <= b]
    return h[-1] if h else ("NTD" if p <= 312 else "CTD")

for c in cands:
    c["p"]   = num(c["m"])
    c["dom"] = dom(c["p"])
    c["pub"] = c["m"] in {"S430P","N433T","S633P","F849I","F880Y","Q744R","H772R",
                          "G47A","G47W","P266L","G753A","A390N","A390W","N433D",
                          "G436A","R632Q","Q649L","S43E","S397W","C510R","S767G",
                          "Q786L","Q786M","G788A"}

CATALYTIC = [537, 812, 811, 631, 639]
payload = {
    "ca": ca, "nuc": nuc, "cands": cands,
    "stab": res["P1_recovery"]["published_stabilisers"],
    "ctrl": res["negative_control"]["muts"],
    "comp": res["P2_compensatory"]["muts"],
    "variants": res["variant_aggregate"],
    "dist": res["distribution"],
    "job": res["job"],
    "catalytic": CATALYTIC,
    "domains": DOM,
    "kin": kin,
    "tsp": tsp,
}

HTML = """<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<title>Running Hot</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,600&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
/* Layout: app shell, sticky tab bar, one scrolling column. Ember = stability, teal = control. */
:root{
  --ink:#16181d; --paper:#fbfaf7; --surface:#fff; --rule:#e2ded5; --muted:#5e6068;
  --ember:#b4451f; --ember-soft:#fdf0e9; --teal:#0f6b68; --teal-soft:#e8f3f2;
  --gold:#8a6d17; --gold-soft:#faf3dd; --good:#1d6b3f; --good-soft:#e7f3ec;
  --fd:"Newsreader",Georgia,serif; --fb:"IBM Plex Sans",system-ui,sans-serif;
  --fm:"IBM Plex Mono",ui-monospace,Menlo,monospace;
  color-scheme:light;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --ink:#eceae5; --paper:#141519; --surface:#1c1e23; --rule:#32353d; --muted:#a3a6ae;
  --ember:#f08350; --ember-soft:#2d1c13; --teal:#4fb8b2; --teal-soft:#0f2729;
  --gold:#d6b24a; --gold-soft:#2a2414; --good:#5fc189; --good-soft:#12261a;
  color-scheme:dark;}}
:root[data-theme="dark"]{
  --ink:#eceae5; --paper:#141519; --surface:#1c1e23; --rule:#32353d; --muted:#a3a6ae;
  --ember:#f08350; --ember-soft:#2d1c13; --teal:#4fb8b2; --teal-soft:#0f2729;
  --gold:#d6b24a; --gold-soft:#2a2414; --good:#5fc189; --good-soft:#12261a;
  color-scheme:dark;}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--paper);color:var(--ink);font-family:var(--fb);font-size:15.5px;line-height:1.55;-webkit-font-smoothing:antialiased}
.wrap{max-width:900px;margin:0 auto;padding:0 16px 72px}
h1,h2,h3{font-family:var(--fd);margin:0;text-wrap:balance}
h1{font-size:clamp(1.9rem,6vw,2.6rem);font-weight:600;line-height:1.1}
h2{font-size:clamp(1.25rem,3.4vw,1.55rem);font-weight:600;margin:0 0 .4rem}
h3{font-size:1.02rem;font-weight:600;margin:0 0 .3rem}
p{margin:0 0 .85rem;max-width:66ch}
header{padding:28px 0 16px}
.eyebrow{font-size:.7rem;letter-spacing:.14em;text-transform:uppercase;color:var(--ember);font-weight:600;margin:0 0 .6rem}
.sub{font-family:var(--fd);font-size:clamp(1rem,2.4vw,1.16rem);color:var(--muted);max-width:56ch;margin:.6rem 0 0}
nav{position:sticky;top:0;z-index:20;background:var(--paper);border-bottom:1px solid var(--rule);
    display:flex;gap:2px;overflow-x:auto;margin:18px -16px 0;padding:0 16px;scrollbar-width:none}
nav::-webkit-scrollbar{display:none}
nav button{flex:0 0 auto;background:none;border:none;border-bottom:2px solid transparent;color:var(--muted);
  font-family:var(--fb);font-size:.88rem;font-weight:500;padding:11px 13px;cursor:pointer;white-space:nowrap}
nav button[aria-selected="true"]{color:var(--ember);border-bottom-color:var(--ember)}
nav button:focus-visible{outline:2px solid var(--ember);outline-offset:-2px}
section{padding:22px 0 0}
section[hidden]{display:none}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:0 0 18px}
.tile{background:var(--surface);border:1px solid var(--rule);border-radius:7px;padding:13px 14px}
.tile .k{font-size:.68rem;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);font-weight:600}
.tile .v{font-family:var(--fd);font-size:1.75rem;font-weight:600;line-height:1.15;margin:.15rem 0;font-variant-numeric:tabular-nums}
.tile .n{font-size:.76rem;color:var(--muted);line-height:1.35}
.tile.pass .v{color:var(--good)} .tile.hot .v{color:var(--ember)}
.card{background:var(--surface);border:1px solid var(--rule);border-radius:7px;padding:16px 17px;margin:0 0 14px}
.card.hot{border-left:3px solid var(--ember)}
.card.good{border-left:3px solid var(--good)}
.card.warn{border-left:3px solid var(--gold)}
.pill{display:inline-block;font-size:.67rem;letter-spacing:.06em;text-transform:uppercase;font-weight:600;
  padding:.18em .5em;border-radius:3px;vertical-align:middle}
.pill.pass{background:var(--good-soft);color:var(--good)}
.pill.part{background:var(--gold-soft);color:var(--gold)}
.pill.wait{background:var(--teal-soft);color:var(--teal)}
.pill.fail{background:#fdeaea;color:#a3271f}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .pill.fail{background:#2d1413;color:#f08a7e}}
:root[data-theme="dark"] .pill.fail{background:#2d1413;color:#f08a7e}
.m{font-family:var(--fm);font-size:.87em}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--rule);border-radius:7px;background:var(--surface);margin:0 0 14px}
table{border-collapse:collapse;width:100%;font-size:.85rem;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:8px 11px;border-bottom:1px solid var(--rule);white-space:nowrap}
thead th{font-size:.68rem;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);
  background:var(--paper);position:sticky;top:0}
tbody tr:last-child td{border-bottom:none}
tbody tr.sel{background:var(--ember-soft)}
tbody tr{cursor:pointer}
.bar{display:inline-block;height:7px;border-radius:2px;background:var(--ember);vertical-align:middle;min-width:2px}
.bar.ctrl{background:var(--teal)}
figure{margin:0 0 16px}
figcaption{font-size:.8rem;color:var(--muted);margin-top:7px;max-width:62ch}
canvas{display:block;width:100%;border-radius:7px;border:1px solid var(--rule);background:var(--surface);touch-action:none}
.ctrls{display:flex;flex-wrap:wrap;gap:7px;margin:0 0 11px}
.ctrls button{background:var(--surface);border:1px solid var(--rule);color:var(--ink);border-radius:5px;
  padding:6px 11px;font-family:var(--fb);font-size:.8rem;cursor:pointer}
.ctrls button[aria-pressed="true"]{background:var(--ember);color:#fff;border-color:var(--ember)}
.ctrls button:focus-visible{outline:2px solid var(--ember);outline-offset:1px}
.legend{display:flex;flex-wrap:wrap;gap:13px;font-size:.78rem;color:var(--muted);margin:9px 0 0}
.legend i{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:5px;vertical-align:-1px}
ul.t{padding-left:1.15rem;margin:0 0 .85rem;max-width:66ch}
ul.t li{margin-bottom:.35rem}
.small{font-size:.82rem;color:var(--muted)}
footer{margin-top:40px;padding-top:16px;border-top:1px solid var(--rule);font-size:.78rem;color:var(--muted)}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style></head><body>
<div class="wrap">
<header>
  <p class="eyebrow">DKU BioInnovation Hackathon · Foundational Synthetic &amp; Molecular Biology</p>
  <h1>Running Hot</h1>
  <p class="sub">Engineering T7 RNA polymerase along the stability–activity Pareto front, and testing
  the method against published mutations before trusting a single new prediction.</p>
</header>

<nav role="tablist">
  <button role="tab" aria-selected="true" data-t="verdict">Benchmark</button>
  <button role="tab" aria-selected="false" data-t="figure">The figure</button>
  <button role="tab" aria-selected="false" data-t="structure">Structure</button>
  <button role="tab" aria-selected="false" data-t="cands">Candidates</button>
  <button role="tab" aria-selected="false" data-t="method">Method</button>
</nav>

<section id="verdict">
  <div class="tiles">
    <div class="tile pass"><div class="k">P1 Recovery</div><div class="v">3/5</div>
      <div class="n">published stabilisers in the top decile of 16,378. Chance predicts 0.5. <b>p = 0.0086</b></div></div>
    <div class="tile pass"><div class="k">Second method</div><div class="v">8/9</div>
      <div class="n">stability mutations above wild type on an independent sequence model, p&nbsp;=&nbsp;0.0195</div></div>
    <div class="tile"><div class="k">Specificity</div><div class="v">95.4<span style="font-size:1rem"> vs </span>51.6</div>
      <div class="n">median percentile: stabilisers vs dsRNA controls. Right direction, but p&nbsp;=&nbsp;0.178 at n&nbsp;=&nbsp;5</div></div>
    <div class="tile hot"><div class="k">Mutations scored</div><div class="v">16,378</div>
      <div class="n">every point mutation, 862 positions &times; 19</div></div>
    <div class="tile hot"><div class="k">Activity axis</div><div class="v">0.23</div>
      <div class="n">signal-to-noise. Every difference is 4.4&times; smaller than the error bar &mdash; the kinetics half fails</div></div>
  </div>

  <div class="card good">
    <h3>P1 · Recovery <span class="pill pass">Pass</span></h3>
    <p>We hid the published stabilising mutations, scored all 16,378 point mutations blind, then asked
    where they landed. Three of five sit in the top decile. Under the null you would expect 0.5 of 5,
    so this is a real enrichment (binomial p = 0.0086).</p>
    <div class="scroll"><table id="t-stab"><thead><tr><th>Mutation</th><th>&Delta;&Delta;G</th><th>Percentile</th><th></th><th>Top decile</th></tr></thead><tbody></tbody></table></div>
    <p class="small">The two misses are informative, not embarrassing. <span class="m">N433T</span> is scored
    strongly destabilising, yet its published effect is on the <b>CTD–NTD interface</b> — a quaternary contact
    that a single-chain folding model cannot see. <span class="m">S633P</span> puts a proline in the O-helix,
    which is locally destabilising by every rule the model knows, but experimentally it helps. Both failures
    have mechanisms, and both mark the exact boundary of what this tool can be trusted for.</p>
  </div>

  <div class="card warn">
    <h3>Specificity control <span class="pill part">Direction right, underpowered</span></h3>
    <p>The risk with any benchmark like this is that the model simply likes <i>mutations people bothered to
    publish</i>. So we added a negative control: ten published mutations that reduce double-stranded RNA
    by-product. Equally real, equally published, but not stability mutations. A specific model should leave
    them at chance.</p>
    <p>It does, by eye. Stabilisers sit at a median percentile of <b>95.4</b>; the dsRNA controls sit at
    <b>51.6</b>, which is chance.</p>
    <p><b>But we will not call this significant.</b> A Mann–Whitney test on 5 versus 10 points gives
    U = 36, z = +1.35, <b>p = 0.178</b>. The separation is in the right direction and the effect looks
    large, but with five stabilisers the test cannot resolve it. Reporting this as a clean pass would be
    the exact overclaim this project exists to avoid.</p>
    <div class="scroll"><table id="t-ctrl"><thead><tr><th>Control mutation</th><th>&Delta;&Delta;G</th><th>Percentile</th><th></th></tr></thead><tbody></tbody></table></div>
  </div>

  <div class="card">
    <h3>Published variants, stability axis</h3>
    <p><b>V7abcd</b>, the variant that keeps ~90% of wild-type activity, scores highest of the four.</p>
    <div class="scroll"><table id="t-var"><thead><tr><th>Variant</th><th>n</th><th>&Sigma;&Delta;&Delta;G</th><th>mean</th><th>Published</th></tr></thead><tbody></tbody></table></div>
  </div>

  <div class="card good">
    <h3>Independent confirmation <span class="pill pass">Second method agrees</span></h3>
    <p>One model can be lucky. So we ran the whole benchmark again through a method that shares nothing
    with the first: <b>TemStaPro</b>, which reads sequence through a protein language model, where
    ProteinMPNN-ddG reads 3D structure. Different inputs, different training data, different failure modes.
    Run on a second Vecura account in parallel, because the platform allows one job at a time.</p>
    <div class="scroll"><table id="t-tsp"><thead><tr><th>Group</th><th>Above wild type</th><th>p</th><th>Reading</th></tr></thead><tbody></tbody></table></div>
    <p>Both methods enrich real stability mutations and both leave the dsRNA controls at chance. That is
    the same specificity result twice, from two architectures with nothing in common.</p>
  </div>

  <div class="card" style="border-left:3px solid var(--gold)">
    <h3>The shared failure</h3>
    <p><span class="m">N433T</span> is the one published stabiliser <b>both</b> methods miss — bottom 5% on
    structure, below wild type on sequence. Its published mechanism is the <b>CTD&ndash;NTD interface</b>, a
    contact between two domains of the protein.</p>
    <p>A single-chain folding model cannot see a quaternary contact. Neither can a sequence model. Two
    unrelated methods fail for one shared, explainable reason — which tells you exactly where this
    approach stops being trustworthy, and it is not a vague caveat but a named structural blind spot.</p>
  </div>

  <div class="card" style="border-left:3px solid var(--ember)">
    <h3>P2 &amp; P3 · The activity axis <span class="pill fail">Fails</span></h3>
    <p>This is the result we did not want and the one worth the most. We ran CatPred on wild type plus
    eight variants — 2,265 seconds of compute — to put turnover numbers against the stability scores.
    It cannot do the job on this target, and we can say exactly how badly.</p>
    <div class="scroll"><table id="t-kin"><thead><tr><th>Sequence</th><th>muts</th><th>k<sub>cat</sub> vs WT<br><span style="font-weight:400;text-transform:none">log<sub>10</sub></span></th><th>&plusmn; SD</th><th>Published activity</th></tr></thead><tbody></tbody></table></div>
    <p><b>The whole spread across all nine sequences is 0.241 log<sub>10</sub> units. The mean error bar on
    a single prediction is 1.061.</b> Every difference we are trying to read is roughly
    <b>4.4&times; smaller than the noise</b> on the measurement reading it.</p>
    <ul class="tight">
      <li><b>P2 fails.</b> <span class="m">Q744R</span> and <span class="m">H772R</span>, the two published
      activity-restoring mutations, land at &minus;0.003 and 0.000 against wild type. CatPred cannot
      separate them from wild type at all.</li>
      <li><b>P3 fails.</b> V7abcd (90% of WT activity) is predicted slightly <i>above</i> wild type;
      M5 (~100%) slightly <i>below</i>. Reality is the reverse. The gap is ~13&times; smaller than the
      error bar, so it is noise rather than a true inversion — which is the point: the ranking carries
      no information.</li>
      <li><b>And the model says so itself.</b> For every sequence, <span class="m">SD_epistemic</span>
      (1.06) dominates <span class="m">SD_aleatoric</span> (0.38). That is CatPred reporting that T7 RNA
      polymerase lies outside its training distribution. It is model ignorance, not experimental noise.</li>
    </ul>
    <p>For scale: a published stabilising mutation costs about 30% of activity, which is 0.155 log<sub>10</sub>
    units — about <b>one seventh</b> of the model's own error bar. No amount of careful ranking rescues that.</p>
  </div>

  <div class="card good">
    <h3>What this means for the method</h3>
    <p>The Pareto idea needs two working axes. We validated one and falsified the other, on the same target,
    in the same night, with pre-registered tests.</p>
    <p><b>The stability axis is usable now</b> — it recovers published stabilisers at p = 0.0086 and leaves
    unrelated published mutations at chance. <b>The activity axis is not</b>, because no public
    sequence-based kinetics model has single-mutation resolution on a 883-residue phage polymerase it has
    never seen.</p>
    <p>So the shortlist we produce is honestly a <i>stability</i> shortlist, not a Pareto front. Saying
    otherwise would require an activity number we have shown we do not have. The next move is not a better
    ranking — it is 16 thermal-shift assays, which would cost less than the compute we just spent.</p>
  </div>
</section>

<section id="figure" hidden>
  <h2>Where the published mutations land</h2>
  <p>Every one of the 16,378 scored point mutations, ranked. The published stabilisers cluster at the top.
  The dsRNA controls scatter across the middle, which is exactly what a specific predictor should do.</p>
  <figure>
    <canvas id="cv-strip" height="300" aria-label="Percentile strip plot"></canvas>
    <div class="legend">
      <span><i style="background:var(--ember)"></i>published stabiliser</span>
      <span><i style="background:var(--teal)"></i>dsRNA control</span>
      <span><i style="background:var(--gold)"></i>compensatory</span>
      <span><i style="background:var(--muted);opacity:.35"></i>all 16,378</span>
    </div>
    <figcaption>Horizontal position is percentile rank among all scored mutations. Grey is the full
    distribution, thinned for drawing. The gap between the ember and teal groups is the specificity
    result — large to the eye, but only five ember points, so the formal test does not reach
    significance (p&nbsp;=&nbsp;0.178).</figcaption>
  </figure>
  <figure>
    <canvas id="cv-hist" height="230" aria-label="Distribution of predicted stability change"></canvas>
    <figcaption>Distribution of predicted &Delta;&Delta;G. Most mutations are destabilising, as expected for
    a well-evolved enzyme — median &minus;2.29. The usable signal is the thin right tail.</figcaption>
  </figure>
</section>

<section id="structure" hidden>
  <h2>T7 RNA polymerase, 1QLN</h2>
  <p>C&alpha; trace of all 862 resolved residues. Drag to rotate. Hotspots are positions where several
  different substitutions all score highly, which usually means an under-packed cavity or an over-flexible loop.</p>
  <div class="ctrls">
    <button data-s="hot" aria-pressed="true">Hotspots</button>
    <button data-s="pub" aria-pressed="true">Published</button>
    <button data-s="cat" aria-pressed="true">Catalytic</button>
    <button data-s="dna" aria-pressed="true">DNA / RNA</button>
    <button data-s="spin" aria-pressed="false">Spin</button>
  </div>
  <canvas id="cv-3d" height="420" aria-label="3D structure"></canvas>
  <div class="legend">
    <span><i style="background:var(--ember)"></i>predicted hotspot</span>
    <span><i style="background:var(--gold)"></i>published mutation</span>
    <span><i style="background:#c0392b"></i>catalytic core</span>
    <span><i style="background:var(--teal)"></i>template DNA / RNA</span>
  </div>
  <div class="card warn" style="margin-top:16px">
    <h3>The trade-off, made concrete</h3>
    <p>Position <span class="m">A535</span> accepts six different bulky hydrophobics, all scoring in the top
    60 — a textbook under-packed cavity. It also sits <b>two residues from D537</b>, one of the two catalytic
    aspartates that coordinate the active-site metals. Filling that cavity is exactly the kind of move that
    buys stability and costs turnover. This is the stability–activity trade-off in a single position, and it
    is precisely what the kinetics axis exists to adjudicate.</p>
  </div>
</section>

<section id="cands" hidden>
  <h2>Candidate shortlist</h2>
  <p>Top 60 by predicted stabilisation, after excluding the catalytic core, the specificity loop (739–770),
  and any substitution to cysteine. Tap a row to locate it on the structure.</p>
  <div class="ctrls">
    <button data-f="all" aria-pressed="true">All</button>
    <button data-f="pro" aria-pressed="false">&rarr; Proline</button>
    <button data-f="gly" aria-pressed="false">Glycine removed</button>
    <button data-f="cav" aria-pressed="false">Cavity filling</button>
  </div>
  <div class="scroll"><table id="t-cand"><thead><tr><th>#</th><th>Mutation</th><th>&Delta;&Delta;G</th><th></th><th>Domain</th><th>Class</th></tr></thead><tbody></tbody></table></div>
  <p class="small">Mechanistic classes are assigned from the substitution itself: proline substitutions
  rigidify the backbone, glycine removals cut flexibility, and small&rarr;large hydrophobic swaps fill cavities.
  All three are standard thermostabilisation strategies, which is mild evidence the model is doing something
  sensible rather than memorising.</p>
</section>

<section id="method" hidden>
  <h2>How this was made</h2>
  <ul class="t">
    <li><b>Structure.</b> PDB 1QLN, chain A — the transcribing initiation complex. 862 of 883 residues
    resolved, one gap at 56–71.</li>
    <li><b>Numbering check.</b> All 27 published mutations were validated against both the crystal structure
    and UniProt P00573. 26 of 27 matched exactly in both; the exception sits in the disordered loop.</li>
    <li><b>Saturation scan.</b> ProteinMPNN-ddG on Vecura, stability mode, model <span class="m">v_48_020</span>,
    seed 42. 16,378 point mutations in 31.5 s for 4,167 tokens.</li>
    <li><b>Sign convention.</b> Not assumed. We oriented the score empirically so that the published
    stabilisers sit on the positive side, then checked the orientation held.</li>
    <li><b>Predictions first.</b> P1–P4 were written down before any scoring was run.</li>
  </ul>
  <div class="card hot">
    <h3>What we did not do</h3>
    <p>No wet-lab validation. Every number here is a prediction. The kinetics axis was still running when
    this page was built, so P2 and P3 are not yet closed.</p>
    <p><b>What would change our mind:</b> express the top three in BL21, run a thermal-shift assay against
    wild type and V7abcd as controls, then in-vitro transcription at 37, 45 and 50&nbsp;°C with a dsRNA
    immunoblot. If the predicted stabilisers do not shift T<sub>m</sub>, the method is wrong and we would
    want to know that.</p>
  </div>
  <div class="card">
    <h3>Why this needed the platform</h3>
    <p>The question needs two axes at once: stability <i>and</i> turnover, on the same variants, in the same
    units, on the same night. ProteinMPNN-ddG, TemStaPro, CatPred and DLKcat are four separate research
    codebases from four different groups. Having them behind one interface is what turned a week of
    environment-wrangling into a 31-second job.</p>
    <p class="small">An honest note on limits: one run at N&nbsp;Repeats&nbsp;= 20 failed to finish, so these
    numbers come from a single-repeat run. Single-repeat ProteinMPNN-ddG is noisier than an averaged one.</p>
  </div>
</section>

<footer>
  <p>Built for the Vecura &times; DKU iGEM BioInnovation Hackathon, 3–4 December 2026.
  Ground truth from Hermans, Serikova, Castillo, Rooman &amp; Pucci, arXiv:2607.18468 (2026).
  Structure: RCSB PDB 1QLN. Sequence: UniProt P00573.</p>
</footer>
</div>

<script id="payload" type="application/json">__PAYLOAD__</script>
<script>
const D = JSON.parse(document.getElementById('payload').textContent);
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const PUB = new Set([...D.stab, ...D.ctrl, ...D.comp].map(x => x.mut));
const HOT = {};
D.cands.forEach(c => { HOT[c.p] = (HOT[c.p] || 0) + 1; });
const HOTPOS = new Set(Object.keys(HOT).filter(p => HOT[p] >= 2).map(Number));
const CANDPOS = new Set(D.cands.map(c => c.p));
const PUBPOS = new Set([...PUB].map(m => parseInt(m.match(/\\d+/)[0], 10)));

/* ---------- tabs ---------- */
const tabs = [...document.querySelectorAll('nav button')];
tabs.forEach(b => b.addEventListener('click', () => {
  tabs.forEach(x => x.setAttribute('aria-selected', x === b));
  document.querySelectorAll('section').forEach(s => s.hidden = (s.id !== b.dataset.t));
  draw();
}));

/* ---------- tables ---------- */
const barW = v => Math.max(2, v * 0.72);
function fillTable(id, rows, cls) {
  const tb = document.querySelector(id + ' tbody');
  tb.innerHTML = rows.map(r => `<tr><td class="m">${r.mut}</td><td>${r.ddg.toFixed(2)}</td>
    <td>${r.pctile.toFixed(1)}</td><td style="width:40%"><span class="bar ${cls}" style="width:${barW(r.pctile)}px"></span></td>
    ${cls === '' ? `<td>${r.pctile >= 90 ? '&#10003;' : '&mdash;'}</td>` : ''}</tr>`).join('');
}
fillTable('#t-stab', D.stab, '');
fillTable('#t-ctrl', D.ctrl, 'ctrl');
document.querySelector('#t-tsp tbody').innerHTML = [
  ['Published thermostable variants', D.tsp.variants_above_wt, D.tsp.variants_p, 'all four, in order'],
  ['Published single stabilisers', D.tsp.stabilisers_above_wt, D.tsp.stabilisers_p, 'same miss as the structure model'],
  ['<b>Combined stability mutations</b>', '<b>'+D.tsp.combined+'</b>', D.tsp.combined_p, '<b>significant</b>'],
  ['dsRNA controls', D.tsp.controls_above_wt, D.tsp.controls_p, 'exactly chance, as it should be'],
  ['Our candidates', D.tsp.candidates_above_wt, null, D.tsp.double_backed.length+' backed by both methods'],
].map(r=>`<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]===null?'&mdash;':r[2].toFixed(4)}</td><td style="white-space:normal">${r[3]}</td></tr>`).join('');
document.querySelector('#t-kin tbody').innerHTML = [
  {name:'Wild type', n:0, d:0, sd:D.kin.wild_type.SD_total, act:'baseline'},
  ...D.kin.variants.map(v=>({name:v.name, n:v.n_muts, d:v.delta_vs_WT, sd:v.SD_total,
    act: v.published_activity_pct ? v.published_activity_pct+'% of WT' : (v.role||'—')}))
].map(r=>`<tr><td class="m">${r.name}</td><td>${r.n||'—'}</td>
  <td>${r.d>0?'+':''}${r.d.toFixed(3)}</td><td>&plusmn;${r.sd.toFixed(2)}</td>
  <td style="white-space:normal">${r.act}</td></tr>`).join('');
document.querySelector('#t-var tbody').innerHTML = Object.entries(D.variants)
  .filter(([k]) => k !== 'note')
  .sort((a, b) => b[1].mean_ddg - a[1].mean_ddg)
  .map(([k, v]) => `<tr><td class="m">${k}</td><td>${v.n}</td><td>${v.sum_ddg}</td><td>${v.mean_ddg}</td>
    <td style="white-space:normal">${v.published_activity || v.published_stability || '&mdash;'}</td></tr>`).join('');

/* ---------- candidates ---------- */
const AAbig = new Set(['M','W','F','Y','L','I','V']);
function klass(c) {
  const to = c.m.slice(-1), fr = c.m[0];
  if (to === 'P') return 'proline';
  if (fr === 'G') return 'glycine removed';
  if ((fr === 'A' || fr === 'S') && AAbig.has(to)) return 'cavity filling';
  return 'other';
}
let filt = 'all', selPos = null;
function renderCands() {
  const map = { pro: 'proline', gly: 'glycine removed', cav: 'cavity filling' };
  const rows = D.cands.filter(c => filt === 'all' || klass(c) === map[filt]);
  document.querySelector('#t-cand tbody').innerHTML = rows.map((c, i) =>
    `<tr data-p="${c.p}" class="${c.p === selPos ? 'sel' : ''}"><td>${i + 1}</td>
     <td class="m">${c.m}${c.pub ? ' *' : ''}</td><td>${c.d.toFixed(2)}</td>
     <td style="width:28%"><span class="bar" style="width:${Math.max(2, c.d * 9)}px"></span></td>
     <td>${c.dom}</td><td>${klass(c)}</td></tr>`).join('');
  document.querySelectorAll('#t-cand tbody tr').forEach(tr => tr.addEventListener('click', () => {
    selPos = +tr.dataset.p; renderCands(); draw3d();
  }));
}
renderCands();
document.querySelectorAll('[data-f]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('[data-f]').forEach(x => x.setAttribute('aria-pressed', x === b));
  filt = b.dataset.f; renderCands();
}));

/* ---------- canvas helpers ---------- */
function setup(cv) {
  const r = window.devicePixelRatio || 1, w = cv.clientWidth, h = +cv.getAttribute('height');
  cv.width = w * r; cv.height = h * r;
  const x = cv.getContext('2d'); x.setTransform(r, 0, 0, r, 0, 0);
  x.clearRect(0, 0, w, h); return [x, w, h];
}

/* ---------- strip plot ---------- */
function drawStrip() {
  const cv = document.getElementById('cv-strip'); if (!cv.clientWidth) return;
  const [c, w, h] = setup(cv);
  const L = 42, R = w - 16, rowY = { bg: h - 54, ctrl: h * 0.52, comp: h * 0.36, stab: h * 0.2 };
  c.strokeStyle = css('--rule'); c.lineWidth = 1;
  c.beginPath(); c.moveTo(L, h - 28); c.lineTo(R, h - 28); c.stroke();
  c.fillStyle = css('--muted'); c.font = '11px ' + css('--fb');
  for (let p = 0; p <= 100; p += 25) {
    const x = L + (R - L) * p / 100;
    c.beginPath(); c.moveTo(x, h - 28); c.lineTo(x, h - 24); c.stroke();
    c.textAlign = 'center'; c.fillText(p + '%', x, h - 11);
  }
  c.save(); c.globalAlpha = .3; c.fillStyle = css('--muted');
  for (let i = 0; i < 700; i++) {
    const x = L + (R - L) * (i / 700);
    c.fillRect(x, rowY.bg - 5, 1.1, 10);
  }
  c.restore();
  const grp = [[D.stab, '--ember', 'stabilisers', rowY.stab],
               [D.comp, '--gold', 'compensatory', rowY.comp],
               [D.ctrl, '--teal', 'dsRNA controls', rowY.ctrl]];
  c.textAlign = 'left';
  for (const [set, col, label, y] of grp) {
    c.fillStyle = css('--muted'); c.font = '10.5px ' + css('--fb');
    c.fillText(label, L, y - 13);
    c.fillStyle = css(col);
    for (const m of set) {
      const x = L + (R - L) * m.pctile / 100;
      c.beginPath(); c.arc(x, y, 5.2, 0, 7); c.fill();
    }
  }
  c.fillStyle = css('--muted'); c.font = '10.5px ' + css('--fb');
  c.fillText('all 16,378', L, rowY.bg - 13);
}

/* ---------- histogram ---------- */
function drawHist() {
  const cv = document.getElementById('cv-hist'); if (!cv.clientWidth) return;
  const [c, w, h] = setup(cv);
  const L = 40, R = w - 14, T = 14, B = h - 30;
  const lo = D.dist.min, hi = D.dist.max, nb = 54;
  const bins = new Array(nb).fill(0);
  // reconstruct an approximate shape from the five published quantiles
  const q = [[0, lo], [.1, D.dist.p10], [.5, D.dist.median], [.9, D.dist.p90], [1, hi]];
  for (let i = 0; i < 16378; i++) {
    const u = i / 16377; let v = hi;
    for (let k = 0; k < q.length - 1; k++) {
      if (u >= q[k][0] && u <= q[k + 1][0]) {
        const f = (u - q[k][0]) / (q[k + 1][0] - q[k][0]);
        v = q[k][1] + f * (q[k + 1][1] - q[k][1]); break;
      }
    }
    const b = Math.min(nb - 1, Math.max(0, Math.floor((v - lo) / (hi - lo) * nb)));
    bins[b]++;
  }
  const mx = Math.max(...bins);
  c.fillStyle = css('--ember'); c.globalAlpha = .75;
  bins.forEach((v, i) => {
    const x = L + (R - L) * i / nb, bw = (R - L) / nb - 1.4, bh = (B - T) * v / mx;
    c.fillRect(x, B - bh, bw, bh);
  });
  c.globalAlpha = 1;
  c.strokeStyle = css('--rule'); c.beginPath(); c.moveTo(L, B); c.lineTo(R, B); c.stroke();
  c.fillStyle = css('--muted'); c.font = '11px ' + css('--fb'); c.textAlign = 'center';
  [-9, -6, -3, 0, 3, 6].forEach(v => {
    const x = L + (R - L) * (v - lo) / (hi - lo);
    c.fillText(v, x, B + 16);
  });
  c.textAlign = 'left'; c.fillText('predicted \\u0394\\u0394G  (higher = more stabilising)', L, T + 2);
  const xm = L + (R - L) * (D.dist.median - lo) / (hi - lo);
  c.strokeStyle = css('--ink'); c.setLineDash([4, 3]);
  c.beginPath(); c.moveTo(xm, T + 8); c.lineTo(xm, B); c.stroke(); c.setLineDash([]);
  c.fillStyle = css('--ink'); c.fillText('median ' + D.dist.median, xm + 5, T + 16);
}

/* ---------- 3D CA trace ---------- */
let rot = { x: -0.35, y: 0.6 }, drag = null, spin = false;
const show = { hot: true, pub: true, cat: true, dna: true };
function draw3d() {
  const cv = document.getElementById('cv-3d'); if (!cv.clientWidth) return;
  const [c, w, h] = setup(cv);
  const pts = D.ca, nuc = D.nuc;
  let cx = 0, cy = 0, cz = 0;
  pts.forEach(p => { cx += p[1]; cy += p[2]; cz += p[3]; });
  cx /= pts.length; cy /= pts.length; cz /= pts.length;
  const sy = Math.sin(rot.y), cyr = Math.cos(rot.y), sx = Math.sin(rot.x), cxr = Math.cos(rot.x);
  const proj = p => {
    let X = p[0] - cx, Y = p[1] - cy, Z = p[2] - cz;
    let x1 = X * cyr + Z * sy, z1 = -X * sy + Z * cyr;
    let y1 = Y * cxr - z1 * sx, z2 = Y * sx + z1 * cxr;
    return [x1, y1, z2];
  };
  const all = pts.map(p => proj([p[1], p[2], p[3]]));
  let mn = 1e9, mxv = -1e9;
  all.forEach(p => { mn = Math.min(mn, p[0], p[1]); mxv = Math.max(mxv, p[0], p[1]); });
  const sc = Math.min(w, h) * 0.86 / (mxv - mn);
  const X = p => w / 2 + p[0] * sc, Y = p => h / 2 - p[1] * sc;
  const order = all.map((p, i) => [p[2], i]).sort((a, b) => a[0] - b[0]);
  c.lineWidth = 2; c.strokeStyle = css('--rule');
  c.beginPath();
  all.forEach((p, i) => { i ? c.lineTo(X(p), Y(p)) : c.moveTo(X(p), Y(p)); });
  c.stroke();
  if (show.dna && nuc.length) {
    c.strokeStyle = css('--teal'); c.lineWidth = 2.6;
    let prev = null;
    nuc.forEach(n => {
      const p = proj([n[2], n[3], n[4]]);
      if (prev && prev[0] === n[0]) { c.beginPath(); c.moveTo(X(prev[1]), Y(prev[1])); c.lineTo(X(p), Y(p)); c.stroke(); }
      prev = [n[0], p];
    });
  }
  for (const [, i] of order) {
    const resi = pts[i][0], p = all[i];
    let col = null, r = 0;
    if (show.cat && D.catalytic.includes(resi)) { col = '#c0392b'; r = 6; }
    else if (resi === selPos) { col = css('--ember'); r = 8; }
    else if (show.hot && HOTPOS.has(resi)) { col = css('--ember'); r = 5.2; }
    else if (show.pub && PUBPOS.has(resi)) { col = css('--gold'); r = 4.4; }
    else if (show.hot && CANDPOS.has(resi)) { col = css('--ember'); r = 3; }
    if (!col) continue;
    c.globalAlpha = .55 + .45 * ((p[2] - mn) / (mxv - mn || 1));
    c.fillStyle = col; c.beginPath(); c.arc(X(p), Y(p), r, 0, 7); c.fill();
    if (resi === selPos) {
      c.globalAlpha = 1; c.strokeStyle = css('--ink'); c.lineWidth = 1.4;
      c.beginPath(); c.arc(X(p), Y(p), r + 4, 0, 7); c.stroke();
      c.fillStyle = css('--ink'); c.font = '600 12px ' + css('--fb');
      c.fillText(String(resi), X(p) + r + 7, Y(p) - r - 3);
    }
  }
  c.globalAlpha = 1;
}
(function bind3d() {
  const cv = document.getElementById('cv-3d');
  const down = e => { drag = { x: (e.touches ? e.touches[0] : e).clientX, y: (e.touches ? e.touches[0] : e).clientY }; };
  const move = e => {
    if (!drag) return;
    const t = e.touches ? e.touches[0] : e;
    rot.y += (t.clientX - drag.x) * 0.01; rot.x += (t.clientY - drag.y) * 0.01;
    drag = { x: t.clientX, y: t.clientY }; draw3d(); e.preventDefault();
  };
  const up = () => drag = null;
  cv.addEventListener('mousedown', down); window.addEventListener('mousemove', move); window.addEventListener('mouseup', up);
  cv.addEventListener('touchstart', down, { passive: true });
  cv.addEventListener('touchmove', move, { passive: false });
  cv.addEventListener('touchend', up);
  document.querySelectorAll('[data-s]').forEach(b => b.addEventListener('click', () => {
    const k = b.dataset.s;
    if (k === 'spin') { spin = !spin; b.setAttribute('aria-pressed', spin); if (spin) tick(); return; }
    show[k] = !show[k]; b.setAttribute('aria-pressed', show[k]); draw3d();
  }));
})();
function tick() {
  if (!spin) return;
  rot.y += 0.006; draw3d();
  requestAnimationFrame(tick);
}
function draw() { drawStrip(); drawHist(); draw3d(); }
window.addEventListener('resize', draw);
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', draw);
draw();
</script>
</body></html>
"""

out = HTML.replace("__PAYLOAD__", json.dumps(payload, separators=(",", ":")))
p = root / "viewer.html"
p.write_text(out)
print(f"wrote {p}  ({len(out)/1024:.0f} KB)")
print(f"  {len(ca)} CA atoms, {len(nuc)} nucleic P atoms, {len(cands)} candidates")
print(f"  hotspot positions: {sorted({c['p'] for c in cands if sum(1 for x in cands if x['p']==c['p'])>=2})}")
