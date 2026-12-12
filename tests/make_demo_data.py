"""Membuat data DEMO SINTETIS (acak, BUKAN sekuens TP53 asli) hanya untuk menguji program.
Untuk tugas sungguhan, ganti dengan BLAST XML dan MSA FASTA dari NCBI/Clustal Omega."""
import random
import xml.etree.ElementTree as ET
from pathlib import Path

AA = "ACDEFGHIKLMNPQRSTVWY"
SPECIES = [("Homo sapiens", "NP_000537.3", 0.0), ("Pan troglodytes", "XP_001172077.2", 0.0),
           ("Mus musculus", "NP_035770.2", 0.22), ("Rattus norvegicus", "NP_112251.2", 0.22),
           ("Bos taurus", "NP_776626.1", 0.18)]


def make(folder="data", seed=1):
    rnd = random.Random(seed)
    folder = Path(folder); folder.mkdir(exist_ok=True)
    ref = "".join(rnd.choice(AA) for _ in range(393))
    msa = {}
    for name, acc, rate in SPECIES:
        s = list(ref)
        for i in range(393):
            r = rate if not (101 <= i < 292) else rate * 0.15   # DBD lebih konservatif
            if rnd.random() < r:
                s[i] = rnd.choice(AA)
        if name == "Bos taurus":                 # gap di N-terminal
            for i in range(30, 36): s[i] = "-"
        if name == "Mus musculus":
            for i in range(60, 64): s[i] = "-"
        msa[f"{name}|{acc}"] = "".join(s)
    with open(folder / "demo_msa.fasta", "w") as f:
        for h, s in msa.items():
            f.write(f">{h}\n{s}\n")

    root = ET.Element("BlastOutput")
    it = ET.SubElement(ET.SubElement(root, "BlastOutput_iterations"), "Iteration")
    ET.SubElement(it, "Iteration_query-len").text = "393"
    hits = ET.SubElement(it, "Iteration_hits")
    for n, (name, acc, rate) in enumerate(SPECIES):
        seq = msa[f"{name}|{acc}"]
        ident = sum(a == b for a, b in zip(ref, seq))
        for k, (a_, bits_) in enumerate([(acc, 700 + 300 * (1 - rate)), ("XP_9999%d.1" % n, 500)]):
            h = ET.SubElement(hits, "Hit")
            ET.SubElement(h, "Hit_num").text = str(n * 2 + k + 1)
            ET.SubElement(h, "Hit_def").text = f"cellular tumor antigen p53 [{name}]"
            ET.SubElement(h, "Hit_accession").text = a_
            ET.SubElement(h, "Hit_len").text = str(len(seq.replace("-", "")))
            hs = ET.SubElement(ET.SubElement(h, "Hit_hsps"), "Hsp")
            for tag, val in [("Hsp_bit-score", bits_), ("Hsp_evalue", 0.0 if k == 0 else 1e-150),
                             ("Hsp_query-from", 1), ("Hsp_query-to", 393),
                             ("Hsp_identity", ident if k == 0 else ident - 40), ("Hsp_align-len", 393)]:
                ET.SubElement(hs, tag).text = str(val)
    ET.ElementTree(root).write(folder / "demo_blast.xml")
