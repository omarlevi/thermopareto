import SwiftUI

// MARK: - Palette  (instrument blue / cyan / violet — deliberately not orange)

extension Color {
    static let bg      = Color(.sRGB, red: 0.035, green: 0.047, blue: 0.071)
    static let surface = Color(.sRGB, red: 0.071, green: 0.090, blue: 0.129)
    static let raised  = Color(.sRGB, red: 0.106, green: 0.133, blue: 0.184)
    static let rule    = Color(.sRGB, red: 0.168, green: 0.204, blue: 0.267)
    static let dim     = Color(.sRGB, red: 0.561, green: 0.612, blue: 0.690)
    static let cyan    = Color(.sRGB, red: 0.133, green: 0.827, blue: 0.933)
    static let violet  = Color(.sRGB, red: 0.655, green: 0.545, blue: 0.980)
    static let lime    = Color(.sRGB, red: 0.455, green: 0.906, blue: 0.549)
    static let amber   = Color(.sRGB, red: 0.984, green: 0.749, blue: 0.141)
    static let rose    = Color(.sRGB, red: 0.957, green: 0.447, blue: 0.714)
}

@main
struct RpolApp: App {
    var body: some Scene {
        WindowGroup { Root().preferredColorScheme(.dark) }
    }
}

struct Root: View {
    var body: some View {
        TabView {
            StructureTab().tabItem { Label("Molecule", systemImage: "atom") }
            ResultsTab().tabItem   { Label("Results",  systemImage: "checkmark.seal") }
            FiguresTab().tabItem   { Label("Figures",  systemImage: "chart.xyaxis.line") }
            CandidatesTab().tabItem{ Label("Hits",     systemImage: "list.number") }
        }
        .tint(.cyan)
    }
}

// MARK: - Chrome

struct Title: View {
    let t: String, sub: String
    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(t).font(.system(size: 27, weight: .semibold, design: .rounded))
                .foregroundStyle(.white)
            Text(sub).font(.system(size: 13)).foregroundStyle(Color.dim).lineLimit(1)
                .minimumScaleFactor(0.75)
        }.frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct Panel<C: View>: View {
    var accent: Color = .rule
    @ViewBuilder var content: C
    var body: some View {
        VStack(alignment: .leading, spacing: 7) { content }
            .padding(13)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Color.surface)
            .overlay(RoundedRectangle(cornerRadius: 11)
                .strokeBorder(accent.opacity(0.45), lineWidth: 1))
            .clipShape(RoundedRectangle(cornerRadius: 11))
    }
}

struct Chip: View {
    let t: String, c: Color
    var body: some View {
        Text(t.uppercased()).font(.system(size: 9, weight: .bold)).tracking(0.8)
            .foregroundStyle(c)
            .padding(.horizontal, 6).padding(.vertical, 3)
            .background(c.opacity(0.16)).clipShape(Capsule())
    }
}

struct Stat: View {
    let k: String, v: String, n: String
    var c: Color = .cyan
    var body: some View {
        VStack(alignment: .leading, spacing: 1) {
            Text(k.uppercased()).font(.system(size: 9, weight: .semibold)).tracking(0.8)
                .foregroundStyle(Color.dim)
            Text(v).font(.system(size: 23, weight: .semibold, design: .rounded))
                .foregroundStyle(c).monospacedDigit().lineLimit(1).minimumScaleFactor(0.6)
            Text(n).font(.system(size: 10.5)).foregroundStyle(Color.dim)
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, minHeight: 86, alignment: .topLeading)
        .padding(10).background(Color.surface)
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }
}

// MARK: - 1 · Molecule (first tab)

struct StructureTab: View {
    @State private var rot = CGSize(width: 0.6, height: -0.35)
    @State private var last = CGSize.zero
    @State private var spin = true
    @State private var showDNA = true
    @State private var showCat = true
    @State private var tick: CGFloat = 0
    @State private var zoom: CGFloat = 1
    @State private var zoomStart: CGFloat = 1
    @State private var pan = CGSize.zero
    @State private var panLast = CGSize.zero
    @State private var panMode = false

    static let zMin: CGFloat = 0.6
    static let zMax: CGFloat = 8.0

    private func setZoom(_ z: CGFloat) {
        zoom = min(max(z, Self.zMin), Self.zMax)
        if zoom <= 1.02 { pan = .zero; panLast = .zero; panMode = false }
    }

    let timer = Timer.publish(every: 1.0 / 30.0, on: .main, in: .common).autoconnect()

    var hotspots: Set<Int> {
        var c: [Int: Int] = [:]
        RH.cands.forEach { c[$0.pos, default: 0] += 1 }
        return Set(c.filter { $0.value >= 2 }.keys)
    }

    var body: some View {
        ZStack {
            Color.bg.ignoresSafeArea()
            VStack(spacing: 10) {
                Title(t: "RPOL·BPT7", sub: "T7 RNA polymerase · 883 aa · PDB 1QLN")
                    .padding(.horizontal, 16).padding(.top, 6)

                Trace(rot: CGSize(width: rot.width + tick, height: rot.height),
                      zoom: zoom, pan: pan,
                      showDNA: showDNA, showCat: showCat, hotspots: hotspots)
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                    .contentShape(Rectangle())
                    .gesture(
                        SimultaneousGesture(
                            DragGesture()
                                .onChanged { v in
                                    spin = false
                                    if panMode {
                                        pan = CGSize(width: panLast.width + v.translation.width,
                                                     height: panLast.height + v.translation.height)
                                    } else {
                                        rot = CGSize(width: last.width + v.translation.width * 0.01,
                                                     height: last.height + v.translation.height * 0.01)
                                    }
                                }
                                .onEnded { _ in last = rot; panLast = pan },
                            MagnificationGesture()
                                .onChanged { v in
                                    spin = false
                                    setZoom(zoomStart * v)
                                }
                                .onEnded { _ in zoomStart = zoom }
                        )
                    )
                    .onTapGesture(count: 2) {
                        withAnimation(.easeOut(duration: 0.22)) {
                            zoom = 1; zoomStart = 1; pan = .zero; panLast = .zero; panMode = false
                        }
                    }

                HStack(spacing: 7) {
                    ZoomKey(sym: "minus") { spin = false; setZoom(zoom / 1.35); zoomStart = zoom }
                    Text(String(format: "%.1f×", zoom))
                        .font(.system(size: 11, weight: .semibold, design: .monospaced))
                        .foregroundStyle(zoom > 1.02 ? Color.cyan : Color.dim)
                        .frame(width: 40)
                    ZoomKey(sym: "plus") { spin = false; setZoom(zoom * 1.35); zoomStart = zoom }
                    Toggle3D(on: $panMode, label: "Pan", c: .cyan)
                    Spacer()
                    Button {
                        withAnimation(.easeOut(duration: 0.22)) {
                            zoom = 1; zoomStart = 1; pan = .zero; panLast = .zero; panMode = false
                        }
                    } label: {
                        Text("Reset").font(.system(size: 11))
                            .foregroundStyle(Color.dim)
                            .padding(.horizontal, 9).padding(.vertical, 5)
                            .background(Color.surface)
                            .clipShape(RoundedRectangle(cornerRadius: 6))
                    }.buttonStyle(.plain)
                }.padding(.horizontal, 16)

                HStack(spacing: 7) {
                    Toggle3D(on: $spin,    label: "Spin", c: .cyan)
                    Toggle3D(on: $showDNA, label: "DNA",  c: .violet)
                    Toggle3D(on: $showCat, label: "Active site", c: .rose)
                    Spacer()
                    Text(panMode ? "drag to pan" : "pinch to zoom · drag to rotate")
                        .font(.system(size: 10)).foregroundStyle(Color.dim)
                }.padding(.horizontal, 16)

                HStack(spacing: 13) {
                    Key(c: .cyan,   t: "\(hotspots.count) hotspots")
                    Key(c: .amber,  t: "published")
                    Key(c: .rose,   t: "catalytic")
                    Key(c: .violet, t: "template DNA")
                }
                .font(.system(size: 10.5)).foregroundStyle(Color.dim)
                .padding(.horizontal, 16).padding(.bottom, 8)
            }
        }
        .onReceive(timer) { _ in if spin { tick += 0.006 } }
    }
}

struct Key: View {
    let c: Color, t: String
    var body: some View {
        HStack(spacing: 4) { Circle().fill(c).frame(width: 7, height: 7); Text(t) }
    }
}

struct Toggle3D: View {
    @Binding var on: Bool
    let label: String, c: Color
    var body: some View {
        Button { on.toggle() } label: {
            Text(label).font(.system(size: 11, weight: .medium))
                .foregroundStyle(on ? Color.bg : Color.dim)
                .padding(.horizontal, 9).padding(.vertical, 5)
                .background(on ? c : Color.surface)
                .clipShape(RoundedRectangle(cornerRadius: 6))
        }.buttonStyle(.plain)
    }
}

struct ZoomKey: View {
    let sym: String
    let action: () -> Void
    var body: some View {
        Button(action: action) {
            Image(systemName: sym)
                .font(.system(size: 11, weight: .bold))
                .foregroundStyle(Color.cyan)
                .frame(width: 28, height: 24)
                .background(Color.surface)
                .clipShape(RoundedRectangle(cornerRadius: 6))
        }.buttonStyle(.plain)
    }
}

struct Trace: View {
    let rot: CGSize
    let zoom: CGFloat
    let pan: CGSize
    let showDNA: Bool, showCat: Bool
    let hotspots: Set<Int>

    var body: some View {
        Canvas { ctx, size in
            let pts = RH.ca
            guard !pts.isEmpty, size.width > 1 else { return }
            var cx: Float = 0, cy: Float = 0, cz: Float = 0
            for p in pts { cx += p[1]; cy += p[2]; cz += p[3] }
            cx /= Float(pts.count); cy /= Float(pts.count); cz /= Float(pts.count)
            let sy = Float(sin(rot.width)), cyr = Float(cos(rot.width))
            let sx = Float(sin(rot.height)), cxr = Float(cos(rot.height))
            func proj(_ x: Float, _ y: Float, _ z: Float) -> (Float, Float, Float) {
                let X = x - cx, Y = y - cy, Z = z - cz
                let x1 = X * cyr + Z * sy, z1 = -X * sy + Z * cyr
                return (x1, Y * cxr - z1 * sx, Y * sx + z1 * cxr)
            }
            let all = pts.map { proj($0[1], $0[2], $0[3]) }
            var mn: Float = 1e9, mx: Float = -1e9
            for p in all { mn = min(mn, p.0, p.1); mx = max(mx, p.0, p.1) }
            let sc = Float(min(size.width, size.height)) * 0.88 * Float(zoom) / max(mx - mn, 1)
            let ox = size.width / 2 + pan.width, oy = size.height / 2 + pan.height
            func X(_ p: (Float, Float, Float)) -> CGFloat { ox + CGFloat(p.0 * sc) }
            func Y(_ p: (Float, Float, Float)) -> CGFloat { oy - CGFloat(p.1 * sc) }

            // backbone, depth-shaded in two passes
            for (lo, hi, alpha, w) in [(Float(-1e9), Float(0), 0.22, 1.4),
                                       (Float(0), Float(1e9), 0.55, 1.8)] {
                var path = Path(); var started = false
                for (i, p) in all.enumerated() {
                    let dz = p.2 - (mn + mx) / 2
                    if dz >= lo && dz < hi {
                        let pt = CGPoint(x: X(p), y: Y(p))
                        if started { path.addLine(to: pt) } else { path.move(to: pt); started = true }
                    } else { started = false }
                    _ = i
                }
                ctx.stroke(path, with: .color(Color.dim.opacity(alpha)), lineWidth: w)
            }

            if showDNA {
                var prevC: Float = -1; var prev: (Float, Float, Float)? = nil
                for n in RH.nucChains {
                    let p = proj(n[2], n[3], n[4])
                    if let pv = prev, prevC == n[0] {
                        var s = Path(); s.move(to: CGPoint(x: X(pv), y: Y(pv)))
                        s.addLine(to: CGPoint(x: X(p), y: Y(p)))
                        ctx.stroke(s, with: .color(Color.violet.opacity(0.9)), lineWidth: 2.6)
                    }
                    prev = p; prevC = n[0]
                }
            }

            let candPos = Set(RH.cands.map(\.pos))
            let pubPos = Set((RH.stab + RH.ctrl + RH.comp).compactMap { Int($0.m.dropFirst().dropLast()) })
            for (i, p) in all.enumerated().sorted(by: { $0.element.2 < $1.element.2 }) {
                let resi = Int(pts[i][0])
                var col: Color? = nil; var r: CGFloat = 0
                if showCat, RH.catalytic.contains(resi) { col = .rose; r = 5.5 }
                else if hotspots.contains(resi)         { col = .cyan; r = 5.0 }
                else if pubPos.contains(resi)           { col = .amber; r = 3.8 }
                else if candPos.contains(resi)          { col = .cyan; r = 2.4 }
                guard let c = col else { continue }
                r *= min(max(sqrt(zoom), 0.85), 2.0)
                let depth = Double((p.2 - mn) / max(mx - mn, 1))
                ctx.fill(Path(ellipseIn: CGRect(x: X(p) - r, y: Y(p) - r, width: r * 2, height: r * 2)),
                         with: .color(c.opacity(0.45 + 0.55 * depth)))
            }
        }
    }
}

// MARK: - 2 · Results

struct ResultsTab: View {
    var body: some View {
        ZStack {
            Color.bg.ignoresSafeArea()
            ScrollView {
                VStack(alignment: .leading, spacing: 11) {
                    Title(t: "Results", sub: "Four predictions, written down before scoring")

                    LazyVGrid(columns: [GridItem(.flexible(), spacing: 8),
                                        GridItem(.flexible(), spacing: 8)], spacing: 8) {
                        Stat(k: "Structure model", v: "\(RH.topDecile)/5",
                             n: "stabilisers in top decile of \(RH.nMut.formatted())", c: .lime)
                        Stat(k: "Sequence model", v: RH.tspCombined,
                             n: "stability mutations above wild type", c: .lime)
                        Stat(k: "Both agree", v: RH.tspAgree,
                             n: "two methods sharing no training data", c: .cyan)
                        Stat(k: "Activity axis", v: "0.23",
                             n: "signal-to-noise — it fails", c: .rose)
                    }

                    Panel(accent: .lime) {
                        HStack { Text("Stability · validated twice").font(.system(size: 15, weight: .semibold)).foregroundStyle(.white)
                                 Spacer(); Chip(t: "Pass", c: .lime) }
                        Text("Two independent methods. ProteinMPNN-ddG reads 3D structure; TemStaPro reads sequence through a language model. They share nothing.")
                            .font(.system(size: 12.5)).foregroundStyle(Color.dim)
                        Divider().overlay(Color.rule)
                        HStack(spacing: 0) {
                            Text("mutation").frame(width: 66, alignment: .leading)
                            Text("ΔΔG").frame(width: 46, alignment: .trailing)
                            Text("pct").frame(width: 42, alignment: .trailing)
                            Spacer()
                            Text("seq").frame(width: 38, alignment: .trailing)
                        }.font(.system(size: 9, weight: .semibold)).foregroundStyle(Color.dim)
                        ForEach(RH.stab) { m in
                            HStack(spacing: 0) {
                                Text(m.m).font(.system(size: 12.5, weight: .medium, design: .monospaced))
                                    .foregroundStyle(.white).frame(width: 66, alignment: .leading)
                                Text(String(format: "%+.2f", m.ddg))
                                    .font(.system(size: 11.5, design: .monospaced))
                                    .foregroundStyle(m.ddg > 0 ? Color.cyan : Color.dim)
                                    .frame(width: 46, alignment: .trailing)
                                Text(String(format: "%.0f", m.pct))
                                    .font(.system(size: 11.5, design: .monospaced))
                                    .foregroundStyle(m.pct >= 90 ? Color.lime : Color.dim)
                                    .frame(width: 42, alignment: .trailing)
                                Spacer()
                                Image(systemName: m.tspUp ? "arrow.up" : "arrow.down")
                                    .font(.system(size: 10, weight: .bold))
                                    .foregroundStyle(m.tspUp ? Color.lime : Color.rose)
                                    .frame(width: 38, alignment: .trailing)
                            }.padding(.vertical, 1.5)
                        }
                        Divider().overlay(Color.rule)
                        Text("Binomial p = \(String(format: "%.4f", RH.binomP)) on structure, \(String(format: "%.4f", RH.tspCombinedP)) on sequence.")
                            .font(.system(size: 11.5)).foregroundStyle(.white)
                    }

                    Panel(accent: .violet) {
                        Text("The shared failure").font(.system(size: 15, weight: .semibold)).foregroundStyle(.white)
                        Text("N433T is the one stabiliser both methods miss — bottom 5% on structure, below wild type on sequence. Its published effect is on the CTD–NTD interface, a contact between two domains. Neither a single-chain folding model nor a sequence model can see that. Two unrelated methods, one reason.")
                            .font(.system(size: 12.5)).foregroundStyle(Color.dim)
                    }

                    Panel(accent: .cyan) {
                        Text("Specificity").font(.system(size: 15, weight: .semibold)).foregroundStyle(.white)
                        Text("Ten published dsRNA-reducing mutations as a negative control — equally real, equally published, not stability mutations. Structure model leaves them at the \(String(format: "%.0f", RH.medCtrl))th percentile against \(String(format: "%.0f", RH.medStab))th for stabilisers. Sequence model puts \(RH.tspControls) above wild type, exactly chance.")
                            .font(.system(size: 12.5)).foregroundStyle(Color.dim)
                        Text("Caveat: Mann–Whitney on 5 vs 10 gives p = \(String(format: "%.3f", RH.mwP)). The direction is right; five points cannot make it significant.")
                            .font(.system(size: 11)).foregroundStyle(Color.amber)
                    }

                    Panel(accent: .rose) {
                        HStack { Text("Activity · falsified").font(.system(size: 15, weight: .semibold)).foregroundStyle(.white)
                                 Spacer(); Chip(t: "Fails", c: .rose) }
                        Text("CatPred on wild type plus eight variants, 2,265 s of compute.")
                            .font(.system(size: 12.5)).foregroundStyle(Color.dim)
                        ForEach(RH.kin.prefix(6)) { k in
                            HStack {
                                Text(k.name).font(.system(size: 11.5, design: .monospaced))
                                    .foregroundStyle(.white).frame(width: 74, alignment: .leading)
                                Text(String(format: "%+.3f", k.d)).font(.system(size: 11, design: .monospaced))
                                    .foregroundStyle(Color.cyan).frame(width: 52, alignment: .trailing)
                                Text(String(format: "±%.2f", k.sd)).font(.system(size: 11, design: .monospaced))
                                    .foregroundStyle(Color.rose).frame(width: 46, alignment: .trailing)
                                Spacer()
                                Text(k.note).font(.system(size: 9.5)).foregroundStyle(Color.dim).lineLimit(1)
                            }
                        }
                        Divider().overlay(Color.rule)
                        Text("Whole spread across nine sequences: \(String(format: "%.3f", RH.snSpread)). Mean error bar on one prediction: \(String(format: "%.3f", RH.snSD)). Every difference is 4.4× smaller than the noise reading it.")
                            .font(.system(size: 12)).foregroundStyle(.white)
                    }

                    Panel(accent: .lime) {
                        Text("Where that leaves us").font(.system(size: 15, weight: .semibold)).foregroundStyle(.white)
                        Text("The Pareto idea needs two axes. We validated one and falsified the other, on the same target, in one night, against predictions written down first. So our shortlist is honestly a stability shortlist, not a Pareto front. Next move is 16 thermal-shift assays — cheaper than the compute we just spent.")
                            .font(.system(size: 12.5)).foregroundStyle(Color.dim)
                    }

                    Panel(accent: .rule) {
                        Text("Not done").font(.system(size: 14, weight: .semibold)).foregroundStyle(.white)
                        Text("No wet lab. Every number is a prediction. One run at 20 repeats failed, so the structure scan is single-repeat and noisier than an average.")
                            .font(.system(size: 11.5)).foregroundStyle(Color.dim)
                    }
                }
                .padding(.horizontal, 16).padding(.top, 6).padding(.bottom, 20)
            }
        }
    }
}

// MARK: - 3 · Figures

struct FiguresTab: View {
    var body: some View {
        ZStack {
            Color.bg.ignoresSafeArea()
            ScrollView {
                VStack(alignment: .leading, spacing: 13) {
                    Title(t: "Figures", sub: "Three charts, one argument")

                    FigBlock(title: "Two methods agree",
                             cap: "Each point is a mutation. Right = structure model likes it, up = sequence model likes it. Both-positive quadrant is where our shortlist lives.") {
                        CrossPlot().frame(height: 250)
                    }

                    FigBlock(title: "Where the published mutations land",
                             cap: "Percentile among all \(RH.nMut.formatted()) scored mutations. Stabilisers cluster high; the dsRNA controls sit mid-range, which is what a specific model should do.") {
                        Strip().frame(height: 170)
                    }

                    FigBlock(title: "The activity axis cannot resolve",
                             cap: "Predicted k_cat against wild type, with each prediction's own error bar. The bars swamp every difference.") {
                        KinPlot().frame(height: 220)
                    }
                }
                .padding(.horizontal, 16).padding(.top, 6).padding(.bottom, 20)
            }
        }
    }
}

struct FigBlock<C: View>: View {
    let title: String, cap: String
    @ViewBuilder var content: C
    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title).font(.system(size: 15, weight: .semibold)).foregroundStyle(.white)
            content
                .padding(9).background(Color.surface)
                .clipShape(RoundedRectangle(cornerRadius: 11))
            Text(cap).font(.system(size: 11)).foregroundStyle(Color.dim)
                .fixedSize(horizontal: false, vertical: true)
        }
    }
}

struct CrossPlot: View {
    var body: some View {
        Canvas { ctx, size in
            let L: CGFloat = 34, R = size.width - 10, T: CGFloat = 10, B = size.height - 24
            let xs = RH.cands.map(\.ddg) + RH.stab.map(\.ddg) + RH.ctrl.map(\.ddg)
            let xlo = min(xs.min() ?? -7, -7), xhi = max(xs.max() ?? 7.5, 7.5)
            let tv = RH.cands.map(\.tsp).filter { $0 > 0 } + RH.stab.map(\.tsp) + RH.ctrl.map(\.tsp)
            let ylo = (tv.min() ?? 0.035) - 0.002, yhi = (tv.max() ?? 0.046) + 0.002
            func X(_ v: Double) -> CGFloat { L + (R - L) * CGFloat((v - xlo) / (xhi - xlo)) }
            func Y(_ v: Double) -> CGFloat { B - (B - T) * CGFloat((v - ylo) / (yhi - ylo)) }

            // quadrant lines at wild type / zero
            let x0 = X(0), y0 = Y(RH.wtTSP)
            for (p1, p2) in [(CGPoint(x: x0, y: T), CGPoint(x: x0, y: B)),
                             (CGPoint(x: L, y: y0), CGPoint(x: R, y: y0))] {
                var pth = Path(); pth.move(to: p1); pth.addLine(to: p2)
                ctx.stroke(pth, with: .color(Color.rule), style: StrokeStyle(lineWidth: 1, dash: [3, 3]))
            }
            ctx.fill(Path(CGRect(x: x0, y: T, width: R - x0, height: y0 - T)),
                     with: .color(Color.lime.opacity(0.07)))

            for c in RH.cands where c.tsp > 0 {
                let r: CGFloat = c.both ? 4.2 : 3.0
                ctx.fill(Path(ellipseIn: CGRect(x: X(c.ddg) - r, y: Y(c.tsp) - r, width: r*2, height: r*2)),
                         with: .color(c.both ? Color.cyan : Color.dim.opacity(0.5)))
            }
            for m in RH.ctrl {
                let r: CGFloat = 3.6
                ctx.fill(Path(ellipseIn: CGRect(x: X(m.ddg) - r, y: Y(m.tsp) - r, width: r*2, height: r*2)),
                         with: .color(Color.violet.opacity(0.85)))
            }
            for m in RH.stab {
                let r: CGFloat = 5.2
                let rect = CGRect(x: X(m.ddg) - r, y: Y(m.tsp) - r, width: r*2, height: r*2)
                ctx.fill(Path(ellipseIn: rect), with: .color(Color.amber))
                ctx.draw(Text(m.m).font(.system(size: 8, weight: .semibold)).foregroundStyle(Color.amber),
                         at: CGPoint(x: X(m.ddg), y: Y(m.tsp) - 12))
            }
            var ax = Path()
            ax.move(to: CGPoint(x: L, y: B)); ax.addLine(to: CGPoint(x: R, y: B))
            ax.move(to: CGPoint(x: L, y: T)); ax.addLine(to: CGPoint(x: L, y: B))
            ctx.stroke(ax, with: .color(Color.rule), lineWidth: 1)
            ctx.draw(Text("structure ΔΔG →").font(.system(size: 9)).foregroundStyle(Color.dim),
                     at: CGPoint(x: (L + R) / 2, y: B + 12))
            ctx.draw(Text("sequence").font(.system(size: 9)).foregroundStyle(Color.dim),
                     at: CGPoint(x: L + 16, y: T + 5))
            ctx.draw(Text("both agree").font(.system(size: 8.5, weight: .semibold)).foregroundStyle(Color.lime),
                     at: CGPoint(x: R - 32, y: T + 8))
        }
    }
}

struct Strip: View {
    var body: some View {
        Canvas { ctx, size in
            let L: CGFloat = 12, R = size.width - 12
            let ay = size.height - 20
            var axis = Path(); axis.move(to: CGPoint(x: L, y: ay)); axis.addLine(to: CGPoint(x: R, y: ay))
            ctx.stroke(axis, with: .color(Color.rule), lineWidth: 1)
            for p in stride(from: 0, through: 100, by: 25) {
                let x = L + (R - L) * CGFloat(p) / 100
                ctx.draw(Text("\(p)").font(.system(size: 8.5)).foregroundStyle(Color.dim),
                         at: CGPoint(x: x, y: ay + 9))
            }
            let rows: [([Mut], Color, String, CGFloat)] = [
                (RH.stab, .amber,  "stabilisers",    0.26),
                (RH.comp, .lime,   "compensatory",   0.50),
                (RH.ctrl, .violet, "dsRNA controls", 0.74),
            ]
            for (set, c, label, fy) in rows {
                let y = size.height * fy
                ctx.draw(Text(label).font(.system(size: 9)).foregroundStyle(Color.dim),
                         at: CGPoint(x: L + 36, y: y - 13))
                var lane = Path(); lane.move(to: CGPoint(x: L, y: y)); lane.addLine(to: CGPoint(x: R, y: y))
                ctx.stroke(lane, with: .color(Color.rule.opacity(0.5)), lineWidth: 0.8)
                for m in set {
                    let x = L + (R - L) * CGFloat(m.pct) / 100
                    ctx.fill(Path(ellipseIn: CGRect(x: x - 4.5, y: y - 4.5, width: 9, height: 9)),
                             with: .color(c))
                }
            }
        }
    }
}

struct KinPlot: View {
    var body: some View {
        Canvas { ctx, size in
            let L: CGFloat = 76, R = size.width - 14, T: CGFloat = 8, B = size.height - 18
            let lim = 1.35
            func X(_ v: Double) -> CGFloat { L + (R - L) * CGFloat((v + lim) / (2 * lim)) }
            let x0 = X(0)
            var zero = Path(); zero.move(to: CGPoint(x: x0, y: T)); zero.addLine(to: CGPoint(x: x0, y: B))
            ctx.stroke(zero, with: .color(Color.rule), style: StrokeStyle(lineWidth: 1, dash: [3, 3]))
            let n = RH.kin.count
            for (i, k) in RH.kin.enumerated() {
                let y = T + (B - T) * (CGFloat(i) + 0.5) / CGFloat(n)
                var bar = Path()
                bar.move(to: CGPoint(x: X(k.d - k.sd), y: y))
                bar.addLine(to: CGPoint(x: X(k.d + k.sd), y: y))
                ctx.stroke(bar, with: .color(Color.rose.opacity(0.45)), lineWidth: 5)
                ctx.fill(Path(ellipseIn: CGRect(x: X(k.d) - 3.5, y: y - 3.5, width: 7, height: 7)),
                         with: .color(Color.cyan))
                ctx.draw(Text(k.name).font(.system(size: 9, design: .monospaced)).foregroundStyle(Color.dim),
                         at: CGPoint(x: L - 40, y: y))
            }
            ctx.draw(Text("k_cat vs wild type  (log₁₀)  ±1 SD").font(.system(size: 9)).foregroundStyle(Color.dim),
                     at: CGPoint(x: (L + R) / 2, y: B + 9))
        }
    }
}

// MARK: - 4 · Hits

struct CandidatesTab: View {
    @State private var onlyBoth = true
    var shown: [Cand] { onlyBoth ? RH.cands.filter(\.both) : RH.cands }

    var body: some View {
        ZStack {
            Color.bg.ignoresSafeArea()
            ScrollView {
                VStack(alignment: .leading, spacing: 10) {
                    Title(t: "Hits", sub: "\(RH.cands.filter(\.both).count) backed by both methods")

                    Toggle3D(on: $onlyBoth, label: onlyBoth ? "Both methods only" : "Showing all 60", c: .cyan)

                    VStack(spacing: 0) {
                        ForEach(Array(shown.enumerated()), id: \.element.id) { i, c in
                            HStack(spacing: 8) {
                                Text("\(i + 1)").font(.system(size: 10, design: .monospaced))
                                    .foregroundStyle(Color.dim).frame(width: 20, alignment: .trailing)
                                Text(c.m).font(.system(size: 13, weight: .medium, design: .monospaced))
                                    .foregroundStyle(.white).frame(width: 62, alignment: .leading)
                                Text(String(format: "%+.2f", c.ddg))
                                    .font(.system(size: 11.5, design: .monospaced))
                                    .foregroundStyle(Color.cyan).frame(width: 46, alignment: .trailing)
                                GeometryReader { g in
                                    ZStack(alignment: .leading) {
                                        Capsule().fill(Color.rule).frame(height: 4)
                                        Capsule().fill(Color.cyan)
                                            .frame(width: max(2, g.size.width * CGFloat(c.ddg / 7.2)), height: 4)
                                    }.frame(height: g.size.height, alignment: .center)
                                }.frame(height: 12)
                                Text(c.dom).font(.system(size: 9.5)).foregroundStyle(Color.dim)
                                    .frame(width: 56, alignment: .leading).lineLimit(1)
                                if c.both {
                                    Image(systemName: "checkmark.circle.fill")
                                        .font(.system(size: 11)).foregroundStyle(Color.lime)
                                }
                            }
                            .padding(.vertical, 6).padding(.horizontal, 10)
                            .background(i % 2 == 0 ? Color.surface : Color.surface.opacity(0.5))
                        }
                    }.clipShape(RoundedRectangle(cornerRadius: 11))

                    Text("Excludes the catalytic core, the specificity loop (739–770) and any substitution to cysteine. Green tick = positive on both the structure and the sequence model.")
                        .font(.system(size: 11)).foregroundStyle(Color.dim)
                }
                .padding(.horizontal, 16).padding(.top, 6).padding(.bottom, 20)
            }
        }
    }
}
