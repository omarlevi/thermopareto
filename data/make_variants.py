"""Build variant sequences for sequence-based predictors (TemStaPro, CatPred, DLKcat).
Uses the full 883-aa T7 RNAP wild-type sequence (UniProt P00573), not the gapped
structure-derived one, so the disordered 56-71 loop is present and numbering is exact.
"""
import sys, textwrap

WT = (
"MNTINIAKNDFSDIELAAIPFNTLADHYGERLAREQLALEHESYEMGEARFRKMFERQLKAGEVADNAAAKPLITTLLPKM"
"IARINDWFEEVKAKRGKRPTAFQFLQEIKPEAVAYITIKTTLACLTSADNTTVQAVASAIGRAIEDEARFGRIRDLEAKHF"
"KKNVEEQLNKRVGHVYKKAFMQVVEADMLSKGLLGGEAWSSWHKEDSIHVGVRCIEMLIESTGMVSLHRQNAGVVGQDSET"
"IELAPEYAEAIATRAGALAGISPMFQPCVVPPKPWTGITGGGYWANGRRPLALVRTHSKKALMRYEDVYMPEVYKAINIAQ"
"NTAWKINKKVLAVANVITKWKHCPVEDIPAIEREELPMKPEDIDMNPEALTAWKRAAAAVYRKDKARKSRRISLEFMLEQA"
"NKFANHKAIWFPYNMDWRGRVYAVSMFNPQGNDMTKGLLTLAKGKPIGKEGYYWLKIHGANCAGVDKVPFPERIKFIEENH"
"ENIMACAKSPLENTWWAEQDSPFCFLAFCFEYAGVQHHGLSYNCSLPLAFDGSCSGIQHFSAMLRDEVGGRAVNLLPSETV"
"QDIYGIVAKKVNEILQADAINGTDNEVVTVTDENTGEISEKVKLGTKALAGQWLAYGVTRSVTKRSVMTLAYGSKEFGFRQ"
"QVLEDTIQPAIDSGKGLMFTQPNQAAGYMAKLIWESVSVTVVAAVEAMNWLKSAAKLLAAEVKDKKTGEILRKRCAVHWVT"
"PDGFPVWQEYKKPIQTRLNLMFLGQFRLQPTINTNKDSEIDAHKQESGIAPNFVHSQDGSHLRKTVVWAHEKYGIESFALI"
"HDSFGTIPADAANLFKAVRETMVDTYESCDVLADFYDQFADQLHESQLDKMPALPAKGNLNLRDILESDFAFA")

def mutate(seq, muts):
    s = list(seq)
    for m in muts:
        wt, pos, mt = m[0], int(m[1:-1]), m[-1]
        if s[pos-1] != wt:
            raise ValueError(f"{m}: expected {wt} at {pos}, found {s[pos-1]}")
        s[pos-1] = mt
    return "".join(s)

def write_fasta(path, records):
    with open(path, "w") as f:
        for name, seq in records:
            f.write(f">{name}\n")
            for i in range(0, len(seq), 60):
                f.write(seq[i:i+60] + "\n")

if __name__ == "__main__":
    sys.path.insert(0, "data")
    from ground_truth import VARIANTS, SINGLE
    print(f"WT length: {len(WT)}")
    assert len(WT) == 883, f"expected 883, got {len(WT)}"

    recs = [("WT_T7RNAP", WT)]
    ok, bad = [], []

    # named multi-mutation variants
    for name, v in VARIANTS.items():
        if not v.get("muts"): 
            print(f"  skip {name}: mutation list not published"); continue
        try:
            recs.append((f"VAR_{name}", mutate(WT, v["muts"]))); ok.append(name)
        except ValueError as e:
            bad.append((name, str(e)))

    # every published single mutation, as its own sequence
    for mut, cls, note, conf in SINGLE:
        try:
            recs.append((f"SGL_{mut}_{cls}", mutate(WT, [mut]))); ok.append(mut)
        except ValueError as e:
            bad.append((mut, str(e)))

    write_fasta("data/benchmark_set.fasta", recs)
    print(f"\nwrote {len(recs)} sequences -> data/benchmark_set.fasta")
    print(f"built OK: {len(ok)}")
    if bad:
        print(f"\nFAILED ({len(bad)}) -- sequence/numbering mismatch:")
        for n, e in bad: print(f"  {n}: {e}")
    else:
        print("all published mutations matched the wild-type sequence exactly")
