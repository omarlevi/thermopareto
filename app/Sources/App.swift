import SwiftUI

// MARK: - Palette

extension Color {
    static let ink     = Color(.sRGB, red: 0.09, green: 0.10, blue: 0.11)
    static let paper   = Color(.sRGB, red: 0.075, green: 0.08, blue: 0.095)
    static let surface = Color(.sRGB, red: 0.11, green: 0.12, blue: 0.14)
    static let rule    = Color(.sRGB, red: 0.20, green: 0.21, blue: 0.24)
    static let muted   = Color(.sRGB, red: 0.64, green: 0.65, blue: 0.68)
    static let ember   = Color(.sRGB, red: 0.94, green: 0.51, blue: 0.31)
    static let teal    = Color(.sRGB, red: 0.31, green: 0.72, blue: 0.70)
    static let gold    = Color(.sRGB, red: 0.84, green: 0.70, blue: 0.29)
    static let good    = Color(.sRGB, red: 0.37, green: 0.76, blue: 0.54)
    static let crimson = Color(.sRGB, red: 0.84, green: 0.29, blue: 0.24)
}

@main
struct RunningHotApp: App {
    var body: some Scene {
        WindowGroup { RootView().preferredColorScheme(.dark) }
    }
}

struct RootView: View {
    var body: some View {
        TabView {
            BenchmarkView()
                .tabItem { Label("Benchmark", systemImage: "checkmark.seal") }
            FigureView()
                .tabItem { Label("Figure", systemImage: "chart.dots.scatter") }
            StructureView()
                .tabItem { Label("Structure", systemImage: "rotate.3d") }
            CandidateView()
                .tabItem { Label("Candidates", systemImage: "list.number") }
        }
        .tint(.ember)
    }
}

// MARK: - Shared chrome

struct Header: View {
    let eyebrow: String, title: String, sub: String
    var body: some View {
        VStack(alignment: .leading, spacing: 5) {
            Text(eyebrow.uppercased())
                .font(.system(size: 10.5, weight: .semibold)).tracking(1.3)
                .foregroundStyle(Color.ember)
            Text(title)
                .font(.system(size: 30, weight: .semibold, design: .serif))
                .foregroundStyle(.white)
            Text(sub)
                .font(.system(size: 14.5, design: .serif))
                .foregroundStyle(Color.muted)
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.bottom, 4)
    }
}

struct Card<C: View>: View {
    var accent: Color = .rule
    @ViewBuilder var content: C
    var body: some View {
        HStack(spacing: 0) {
            Rectangle().fill(accent).frame(width: 3)
            VStack(alignment: .leading, spacing: 8) { content }
                .padding(.horizontal, 14).padding(.vertical, 13)
                .frame(maxWidth: .infinity, alignment: .leading)
        }
        .background(Color.surface)
        .clipShape(RoundedRectangle(cornerRadius: 9))
    }
}

struct Pill: View {
    let text: String, color: Color
    var body: some View {
        Text(text.uppercased())
            .font(.system(size: 9.5, weight: .bold)).tracking(0.7)
            .foregroundStyle(color)
            .padding(.horizontal, 7).padding(.vertical, 3)
            .background(color.opacity(0.17))
            .clipShape(Capsule())
    }
}

struct Tile: View {
    let k: String, v: String, n: String
    var color: Color = .white
    var body: some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(k.uppercased()).font(.system(size: 9.5, weight: .semibold)).tracking(0.9)
                .foregroundStyle(Color.muted)
            Text(v).font(.system(size: 26, weight: .semibold, design: .serif))
                .foregroundStyle(color).monospacedDigit()
            Text(n).font(.system(size: 11)).foregroundStyle(Color.muted)
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, minHeight: 104, alignment: .topLeading)
        .padding(12)
        .background(Color.surface)
        .clipShape(RoundedRectangle(cornerRadius: 9))
    }
}

/// Horizontal percentile bar used in the mutation tables.
struct PctBar: View {
    let pct: Double, color: Color
    var body: some View {
        GeometryReader { g in
            ZStack(alignment: .leading) {
                Capsule().fill(Color.rule).frame(height: 5)
                Capsule().fill(color).frame(width: g.size.width * pct / 100, height: 5)
            }
            .frame(height: g.size.height, alignment: .center)
        }
        .frame(height: 12)
    }
}

struct MutRow: View {
    let m: Mut, color: Color, flagTop: Bool
    var body: some View {
        HStack(spacing: 9) {
            Text(m.m).font(.system(size: 13, weight: .medium, design: .monospaced))
                .foregroundStyle(.white).frame(width: 64, alignment: .leading)
            Text(String(format: "%+.2f", m.ddg))
                .font(.system(size: 12.5, design: .monospaced))
                .foregroundStyle(Color.muted).frame(width: 52, alignment: .trailing)
            PctBar(pct: m.pct, color: color)
            Text(String(format: "%.1f", m.pct))
                .font(.system(size: 12.5, design: .monospaced))
                .foregroundStyle(.white).frame(width: 40, alignment: .trailing)
            if flagTop {
                Image(systemName: m.pct >= 90 ? "checkmark" : "minus")
                    .font(.system(size: 11, weight: .bold))
                    .foregroundStyle(m.pct >= 90 ? Color.good : Color.muted)
                    .frame(width: 14)
            }
        }
        .padding(.vertical, 3)
    }
}

// MARK: - Benchmark

struct BenchmarkView: View {
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 13) {
                    Header(eyebrow: "DKU BioInnovation Hackathon",
                           title: "Running Hot",
                           sub: "Engineering T7 RNA polymerase along the stability–activity Pareto front.")

                    LazyVGrid(columns: [GridItem(.flexible(), spacing: 9),
                                        GridItem(.flexible(), spacing: 9)], spacing: 9) {
                        Tile(k: "P1 Recovery", v: "\(RH.topDecile)/5",
                             n: "stabilisers in the top decile of \(RH.nMut.formatted()). Chance: 0.5",
                             color: .good)
                        Tile(k: "Binomial p", v: String(format: "%.4f", RH.binomP),
                             n: "probability of this by chance alone", color: .good)
                        Tile(k: "Specificity", v: "95 vs 52",
                             n: "median percentile: stabilisers vs dsRNA controls", color: .gold)
                        Tile(k: "Activity axis", v: "0.23",
                             n: "signal-to-noise. 4.4× smaller than the error bar — it fails",
                             color: .crimson)
                    }

                    Card(accent: .good) {
                        HStack { Text("P1 · Recovery").font(.headline).foregroundStyle(.white)
                                 Spacer(); Pill(text: "Pass", color: .good) }
                        Text("We hid the published stabilising mutations, scored all \(RH.nMut.formatted()) point mutations blind, then asked where they landed.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                        Divider().overlay(Color.rule)
                        ForEach(RH.stab) { MutRow(m: $0, color: .ember, flagTop: true) }
                        Divider().overlay(Color.rule)
                        Text("The two misses are informative. N433T acts on the CTD–NTD interface, a quaternary contact a single-chain folding model cannot see. S633P puts a proline in the O-helix, locally destabilising by every rule the model knows. Both failures have mechanisms.")
                            .font(.system(size: 12)).foregroundStyle(Color.muted)
                    }

                    Card(accent: .gold) {
                        HStack { Text("Specificity control").font(.headline).foregroundStyle(.white)
                                 Spacer(); Pill(text: "Underpowered", color: .gold) }
                        Text("Ten published dsRNA-reducing mutations. Equally real, equally published, but not stability mutations. A specific model should leave them at chance — and it does, by eye.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                        Divider().overlay(Color.rule)
                        ForEach(RH.ctrl) { MutRow(m: $0, color: .teal, flagTop: false) }
                        Divider().overlay(Color.rule)
                        Text(String(format: "But we will not call it significant. Mann–Whitney on 5 vs 10 gives U = %.0f, z = %+.2f, p = %.3f. The direction is right and the effect looks large, but five points cannot resolve it. Reporting this as a clean pass would be the exact overclaim this project exists to avoid.",
                                    RH.mwU, RH.mwZ, RH.mwP))
                            .font(.system(size: 12)).foregroundStyle(Color.muted)
                    }

                    Card(accent: .crimson) {
                        HStack { Text("P2 & P3 · Activity axis").font(.headline).foregroundStyle(.white)
                                 Spacer(); Pill(text: "Fails", color: .crimson) }
                        Text("We ran CatPred on wild type plus eight variants — 2,265 seconds of compute — to put turnover numbers against the stability scores. It cannot do the job on this target, and we can say exactly how badly.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                        Divider().overlay(Color.rule)
                        ForEach(RH.kin) { k in
                            HStack(spacing: 8) {
                                Text(k.name).font(.system(size: 12.5, weight: .medium, design: .monospaced))
                                    .foregroundStyle(.white).frame(width: 76, alignment: .leading)
                                Text(String(format: "%+.3f", k.d))
                                    .font(.system(size: 12, design: .monospaced))
                                    .foregroundStyle(Color.ember).frame(width: 56, alignment: .trailing)
                                Text(String(format: "±%.2f", k.sd))
                                    .font(.system(size: 12, design: .monospaced))
                                    .foregroundStyle(Color.crimson).frame(width: 48, alignment: .trailing)
                                Spacer()
                                Text(k.note).font(.system(size: 10.5)).foregroundStyle(Color.muted)
                                    .lineLimit(1)
                            }.padding(.vertical, 2)
                        }
                        Divider().overlay(Color.rule)
                        Text(String(format: "The whole spread across all nine sequences is %.3f log₁₀ units. The mean error bar on one prediction is %.3f. Every difference we are trying to read is 4.4× smaller than the noise on the measurement reading it.", RH.snSpread, RH.snSD))
                            .font(.system(size: 12.5)).foregroundStyle(.white)
                        Text("P2 fails: Q744R and H772R, the two published activity-restoring mutations, land at −0.003 and 0.000 against wild type. P3 fails: V7abcd (90% of WT) is predicted above wild type, M5 (~100%) below — reality is the reverse, though the gap is pure noise. And SD_epistemic (1.06) dominates SD_aleatoric (0.38) throughout: CatPred is telling us T7 RNA polymerase is outside its training distribution.")
                            .font(.system(size: 12)).foregroundStyle(Color.muted)
                    }

                    Card(accent: .good) {
                        Text("What this means").font(.headline).foregroundStyle(.white)
                        Text("The Pareto idea needs two working axes. We validated one and falsified the other, on the same target, in one night, with pre-registered tests.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                        Text("So our shortlist is honestly a stability shortlist, not a Pareto front. Claiming otherwise would need an activity number we have shown we do not have. The next move is not a better ranking — it is 16 thermal-shift assays, which would cost less than the compute we just spent.")
                            .font(.system(size: 12.5)).foregroundStyle(Color.muted)
                    }

                    Card(accent: .ember) {
                        Text("Published variants").font(.headline).foregroundStyle(.white)
                        Text("Aggregate of single-mutation scores. V7abcd — the variant that keeps ~90% of wild-type activity — ranks highest.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                        Divider().overlay(Color.rule)
                        ForEach(RH.variants) { v in
                            HStack(spacing: 9) {
                                Text(v.name).font(.system(size: 13, weight: .medium, design: .monospaced))
                                    .foregroundStyle(.white).frame(width: 84, alignment: .leading)
                                Text("n=\(v.n)").font(.system(size: 12)).foregroundStyle(Color.muted)
                                    .frame(width: 34, alignment: .leading)
                                Text(String(format: "%+.2f", v.mean))
                                    .font(.system(size: 12.5, design: .monospaced))
                                    .foregroundStyle(v.mean > 0 ? Color.good : Color.muted)
                                    .frame(width: 50, alignment: .trailing)
                                Spacer()
                                Text(v.act.map { "\($0)% WT" } ?? "—")
                                    .font(.system(size: 11.5)).foregroundStyle(Color.muted)
                            }.padding(.vertical, 2)
                        }
                    }

                    Card(accent: .crimson) {
                        Text("What we did not do").font(.headline).foregroundStyle(.white)
                        Text("No wet-lab validation. Every number here is a prediction. One run at N Repeats = 20 failed to finish, so these come from a single-repeat run, which is noisier than an averaged one.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                        Text("What would change our mind: express the top three in BL21, thermal-shift assay against wild type and V7abcd as controls, then IVT at 37/45/50 °C with a dsRNA immunoblot.")
                            .font(.system(size: 12)).foregroundStyle(Color.muted)
                    }
                }
                .padding(16)
            }
            .background(Color.paper)
            .navigationBarHidden(true)
        }
    }
}

// MARK: - Figure

struct FigureView: View {
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 13) {
                    Text("Where the published mutations land")
                        .font(.system(size: 22, weight: .semibold, design: .serif))
                        .foregroundStyle(.white)
                    Text("All \(RH.nMut.formatted()) scored point mutations, ranked by percentile. Stabilisers cluster at the top; the dsRNA controls scatter across the middle.")
                        .font(.system(size: 13.5)).foregroundStyle(Color.muted)

                    StripPlot().frame(height: 250)
                        .background(Color.surface)
                        .clipShape(RoundedRectangle(cornerRadius: 9))

                    HStack(spacing: 14) {
                        LegendDot(c: .ember, t: "stabiliser")
                        LegendDot(c: .teal,  t: "dsRNA control")
                        LegendDot(c: .gold,  t: "compensatory")
                    }.font(.system(size: 11.5)).foregroundStyle(Color.muted)

                    Card(accent: .ember) {
                        Text("Reading this figure").font(.headline).foregroundStyle(.white)
                        Text("The gap between the ember row and the teal row is the specificity result. It is large to the eye. With only five ember points the formal test does not reach significance (p = 0.178), which is why we report it as a direction rather than a finding.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                    }

                    Text("Distribution of predicted ΔΔG")
                        .font(.system(size: 17, weight: .semibold, design: .serif))
                        .foregroundStyle(.white).padding(.top, 4)
                    Histogram().frame(height: 170)
                        .background(Color.surface)
                        .clipShape(RoundedRectangle(cornerRadius: 9))
                    Text("Most mutations are destabilising, as expected for a well-evolved enzyme — median \(String(format: "%.2f", RH.dMed)). The usable signal is the thin right tail.")
                        .font(.system(size: 12)).foregroundStyle(Color.muted)
                }
                .padding(16)
            }
            .background(Color.paper)
            .navigationBarHidden(true)
        }
    }
}

struct LegendDot: View {
    let c: Color, t: String
    var body: some View {
        HStack(spacing: 4) {
            Circle().fill(c).frame(width: 8, height: 8)
            Text(t)
        }
    }
}

struct StripPlot: View {
    var body: some View {
        Canvas { ctx, size in
            let L: CGFloat = 16, R = size.width - 16
            let rows: [(String, [Mut], Color, CGFloat)] = [
                ("stabilisers",   RH.stab, .ember, 0.22),
                ("compensatory",  RH.comp, .gold,  0.45),
                ("dsRNA controls", RH.ctrl, .teal, 0.68),
            ]
            // axis
            let ay = size.height - 26
            var axis = Path(); axis.move(to: CGPoint(x: L, y: ay)); axis.addLine(to: CGPoint(x: R, y: ay))
            ctx.stroke(axis, with: .color(.rule), lineWidth: 1)
            for p in stride(from: 0, through: 100, by: 25) {
                let x = L + (R - L) * CGFloat(p) / 100
                var t = Path(); t.move(to: CGPoint(x: x, y: ay)); t.addLine(to: CGPoint(x: x, y: ay + 4))
                ctx.stroke(t, with: .color(.rule), lineWidth: 1)
                ctx.draw(Text("\(p)%").font(.system(size: 9)).foregroundStyle(Color.muted),
                         at: CGPoint(x: x, y: ay + 13))
            }
            // background density band
            for i in 0..<160 {
                let x = L + (R - L) * CGFloat(i) / 160
                let r = CGRect(x: x, y: ay - 26, width: 1.2, height: 9)
                ctx.fill(Path(r), with: .color(Color.muted.opacity(0.3)))
            }
            ctx.draw(Text("all \(RH.nMut.formatted())").font(.system(size: 9.5)).foregroundStyle(Color.muted),
                     at: CGPoint(x: L + 34, y: ay - 34))
            for (label, set, col, fy) in rows {
                let y = size.height * fy
                ctx.draw(Text(label).font(.system(size: 9.5)).foregroundStyle(Color.muted),
                         at: CGPoint(x: L + 36, y: y - 15))
                for m in set {
                    let x = L + (R - L) * CGFloat(m.pct) / 100
                    let d = CGRect(x: x - 4.5, y: y - 4.5, width: 9, height: 9)
                    ctx.fill(Path(ellipseIn: d), with: .color(col))
                }
            }
        }
    }
}

struct Histogram: View {
    var body: some View {
        Canvas { ctx, size in
            let L: CGFloat = 18, R = size.width - 14, T: CGFloat = 14, B = size.height - 22
            let lo = RH.dMin, hi = RH.dMax, nb = 42
            // shape reconstructed from the published quantiles
            let q: [(Double, Double)] = [(0, lo), (0.1, RH.dP10), (0.5, RH.dMed), (0.9, RH.dP90), (1, hi)]
            var bins = [Int](repeating: 0, count: nb)
            for i in 0..<4000 {
                let u = Double(i) / 3999
                var v = hi
                for k in 0..<(q.count - 1) where u >= q[k].0 && u <= q[k + 1].0 {
                    let f = (u - q[k].0) / (q[k + 1].0 - q[k].0)
                    v = q[k].1 + f * (q[k + 1].1 - q[k].1); break
                }
                let b = min(nb - 1, max(0, Int((v - lo) / (hi - lo) * Double(nb))))
                bins[b] += 1
            }
            let mx = CGFloat(bins.max() ?? 1)
            for (i, v) in bins.enumerated() {
                let x = L + (R - L) * CGFloat(i) / CGFloat(nb)
                let bw = (R - L) / CGFloat(nb) - 1.2
                let bh = (B - T) * CGFloat(v) / mx
                ctx.fill(Path(CGRect(x: x, y: B - bh, width: bw, height: bh)),
                         with: .color(Color.ember.opacity(0.8)))
            }
            var ax = Path(); ax.move(to: CGPoint(x: L, y: B)); ax.addLine(to: CGPoint(x: R, y: B))
            ctx.stroke(ax, with: .color(.rule), lineWidth: 1)
            for v in stride(from: -9.0, through: 6.0, by: 3.0) {
                let x = L + (R - L) * CGFloat((v - lo) / (hi - lo))
                ctx.draw(Text("\(Int(v))").font(.system(size: 9)).foregroundStyle(Color.muted),
                         at: CGPoint(x: x, y: B + 11))
            }
            let xm = L + (R - L) * CGFloat((RH.dMed - lo) / (hi - lo))
            var md = Path(); md.move(to: CGPoint(x: xm, y: T)); md.addLine(to: CGPoint(x: xm, y: B))
            ctx.stroke(md, with: .color(.white), style: StrokeStyle(lineWidth: 1, dash: [3, 3]))
        }
    }
}

// MARK: - Structure

struct StructureView: View {
    @State private var rot = CGSize(width: 0.6, height: -0.35)
    @State private var last = CGSize.zero
    @State private var showHot = true
    @State private var showPub = true
    @State private var showCat = true
    @State private var showDNA = true
    @State private var selected: Int? = nil

    var hotspots: Set<Int> {
        var c: [Int: Int] = [:]
        RH.cands.forEach { c[$0.pos, default: 0] += 1 }
        return Set(c.filter { $0.value >= 2 }.keys)
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    Text("T7 RNA polymerase, 1QLN")
                        .font(.system(size: 22, weight: .semibold, design: .serif))
                        .foregroundStyle(.white)
                    Text("Cα trace of all 862 resolved residues. Drag to rotate.")
                        .font(.system(size: 13.5)).foregroundStyle(Color.muted)

                    HStack(spacing: 7) {
                        Toggle3D(on: $showHot, label: "Hotspots", color: .ember)
                        Toggle3D(on: $showPub, label: "Published", color: .gold)
                        Toggle3D(on: $showCat, label: "Catalytic", color: .crimson)
                        Toggle3D(on: $showDNA, label: "DNA", color: .teal)
                    }

                    TraceCanvas(rot: rot, showHot: showHot, showPub: showPub,
                                showCat: showCat, showDNA: showDNA,
                                hotspots: hotspots, selected: selected)
                        .frame(height: 340)
                        .background(Color.surface)
                        .clipShape(RoundedRectangle(cornerRadius: 9))
                        .gesture(
                            DragGesture()
                                .onChanged { v in
                                    rot = CGSize(width: last.width + v.translation.width * 0.01,
                                                 height: last.height + v.translation.height * 0.01)
                                }
                                .onEnded { _ in last = rot }
                        )

                    Card(accent: .gold) {
                        Text("The trade-off, in one position").font(.headline).foregroundStyle(.white)
                        Text("A535 accepts six different bulky hydrophobics, all in the top 60 — a textbook under-packed cavity. It also sits two residues from D537, one of the catalytic aspartates that coordinate the active-site metals.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                        Text("Filling that cavity is exactly the move that buys stability and costs turnover. This is why the method needs two axes, not one.")
                            .font(.system(size: 13)).foregroundStyle(Color.muted)
                    }
                }
                .padding(16)
            }
            .background(Color.paper)
            .navigationBarHidden(true)
        }
    }
}

struct Toggle3D: View {
    @Binding var on: Bool
    let label: String, color: Color
    var body: some View {
        Button { on.toggle() } label: {
            Text(label).font(.system(size: 11.5, weight: .medium))
                .foregroundStyle(on ? Color.black : Color.muted)
                .padding(.horizontal, 9).padding(.vertical, 6)
                .background(on ? color : Color.surface)
                .clipShape(RoundedRectangle(cornerRadius: 6))
        }.buttonStyle(.plain)
    }
}

struct TraceCanvas: View {
    let rot: CGSize
    let showHot: Bool, showPub: Bool, showCat: Bool, showDNA: Bool
    let hotspots: Set<Int>
    let selected: Int?

    var body: some View {
        Canvas { ctx, size in
            let pts = RH.ca
            guard !pts.isEmpty else { return }
            var cx: Float = 0, cy: Float = 0, cz: Float = 0
            for p in pts { cx += p[1]; cy += p[2]; cz += p[3] }
            cx /= Float(pts.count); cy /= Float(pts.count); cz /= Float(pts.count)

            let sy = Float(sin(rot.width)), cyr = Float(cos(rot.width))
            let sx = Float(sin(rot.height)), cxr = Float(cos(rot.height))
            func proj(_ x: Float, _ y: Float, _ z: Float) -> (Float, Float, Float) {
                let X = x - cx, Y = y - cy, Z = z - cz
                let x1 = X * cyr + Z * sy, z1 = -X * sy + Z * cyr
                let y1 = Y * cxr - z1 * sx, z2 = Y * sx + z1 * cxr
                return (x1, y1, z2)
            }
            let all = pts.map { proj($0[1], $0[2], $0[3]) }
            var mn: Float = 1e9, mx: Float = -1e9
            for p in all { mn = min(mn, p.0, p.1); mx = max(mx, p.0, p.1) }
            let sc = Float(min(size.width, size.height)) * 0.84 / (mx - mn)
            func X(_ p: (Float, Float, Float)) -> CGFloat { size.width / 2 + CGFloat(p.0 * sc) }
            func Y(_ p: (Float, Float, Float)) -> CGFloat { size.height / 2 - CGFloat(p.1 * sc) }

            var bb = Path()
            for (i, p) in all.enumerated() {
                i == 0 ? bb.move(to: CGPoint(x: X(p), y: Y(p))) : bb.addLine(to: CGPoint(x: X(p), y: Y(p)))
            }
            ctx.stroke(bb, with: .color(Color.rule), lineWidth: 1.6)

            if showDNA {
                var prevChain: Float = -1
                var prev: (Float, Float, Float)? = nil
                for n in RH.nucChains {
                    let p = proj(n[2], n[3], n[4])
                    if let pv = prev, prevChain == n[0] {
                        var seg = Path()
                        seg.move(to: CGPoint(x: X(pv), y: Y(pv)))
                        seg.addLine(to: CGPoint(x: X(p), y: Y(p)))
                        ctx.stroke(seg, with: .color(Color.teal), lineWidth: 2.4)
                    }
                    prev = p; prevChain = n[0]
                }
            }

            let candPos = Set(RH.cands.map(\.pos))
            let pubPos = Set((RH.stab + RH.ctrl + RH.comp).compactMap { Int($0.m.dropFirst().dropLast()) })
            let order = all.enumerated().sorted { $0.element.2 < $1.element.2 }
            for (i, p) in order {
                let resi = Int(pts[i][0])
                var col: Color? = nil; var r: CGFloat = 0
                if showCat, RH.catalytic.contains(resi) { col = .crimson; r = 5.5 }
                else if resi == selected { col = .ember; r = 7 }
                else if showHot, hotspots.contains(resi) { col = .ember; r = 4.8 }
                else if showPub, pubPos.contains(resi) { col = .gold; r = 4.0 }
                else if showHot, candPos.contains(resi) { col = .ember; r = 2.6 }
                guard let c = col else { continue }
                let depth = Double((p.2 - mn) / max(mx - mn, 1))
                let d = CGRect(x: X(p) - r, y: Y(p) - r, width: r * 2, height: r * 2)
                ctx.fill(Path(ellipseIn: d), with: .color(c.opacity(0.55 + 0.45 * depth)))
            }
        }
    }
}

// MARK: - Candidates

struct CandidateView: View {
    @State private var filter = "all"
    let big: Set<Character> = ["M", "W", "F", "Y", "L", "I", "V"]

    func klass(_ c: Cand) -> String {
        let to = c.m.last!, fr = c.m.first!
        if to == "P" { return "proline" }
        if fr == "G" { return "glycine removed" }
        if (fr == "A" || fr == "S") && big.contains(to) { return "cavity filling" }
        return "other"
    }
    var shown: [Cand] {
        filter == "all" ? RH.cands : RH.cands.filter { klass($0) == filter }
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    Text("Candidate shortlist")
                        .font(.system(size: 22, weight: .semibold, design: .serif))
                        .foregroundStyle(.white)
                    Text("Top 60 by predicted stabilisation, after excluding the catalytic core, the specificity loop (739–770) and any substitution to cysteine.")
                        .font(.system(size: 13.5)).foregroundStyle(Color.muted)

                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 7) {
                            ForEach(["all", "proline", "glycine removed", "cavity filling"], id: \.self) { f in
                                Button { filter = f } label: {
                                    Text(f == "all" ? "All" : f)
                                        .font(.system(size: 11.5, weight: .medium))
                                        .foregroundStyle(filter == f ? .black : Color.muted)
                                        .padding(.horizontal, 10).padding(.vertical, 6)
                                        .background(filter == f ? Color.ember : Color.surface)
                                        .clipShape(RoundedRectangle(cornerRadius: 6))
                                }.buttonStyle(.plain)
                            }
                        }
                    }

                    VStack(spacing: 0) {
                        ForEach(Array(shown.enumerated()), id: \.element.id) { i, c in
                            HStack(spacing: 9) {
                                Text("\(i + 1)").font(.system(size: 11, design: .monospaced))
                                    .foregroundStyle(Color.muted).frame(width: 22, alignment: .trailing)
                                Text(c.m).font(.system(size: 13.5, weight: .medium, design: .monospaced))
                                    .foregroundStyle(.white).frame(width: 64, alignment: .leading)
                                Text(String(format: "%+.2f", c.ddg))
                                    .font(.system(size: 12.5, design: .monospaced))
                                    .foregroundStyle(Color.ember).frame(width: 50, alignment: .trailing)
                                GeometryReader { g in
                                    ZStack(alignment: .leading) {
                                        Capsule().fill(Color.rule).frame(height: 5)
                                        Capsule().fill(Color.ember)
                                            .frame(width: g.size.width * CGFloat(c.ddg / 7.2), height: 5)
                                    }.frame(height: g.size.height, alignment: .center)
                                }.frame(height: 14)
                                Text(c.dom).font(.system(size: 10.5)).foregroundStyle(Color.muted)
                                    .frame(width: 72, alignment: .leading).lineLimit(1)
                            }
                            .padding(.vertical, 7).padding(.horizontal, 11)
                            .background(i % 2 == 0 ? Color.surface : Color.surface.opacity(0.55))
                        }
                    }
                    .clipShape(RoundedRectangle(cornerRadius: 9))

                    Text("Classes are assigned from the substitution itself: prolines rigidify the backbone, glycine removals cut flexibility, small→large hydrophobic swaps fill cavities. All three are standard thermostabilisation strategies, which is mild evidence the model is doing something sensible rather than memorising.")
                        .font(.system(size: 12)).foregroundStyle(Color.muted)
                }
                .padding(16)
            }
            .background(Color.paper)
            .navigationBarHidden(true)
        }
    }
}
