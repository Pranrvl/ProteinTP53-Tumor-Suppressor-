"""Membaca dan memvalidasi Multiple Sequence Alignment (FASTA)."""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import AMINO_ACIDS
from .fasta_io import read_fasta

GAP = "-"


@dataclass
class MSA:
    names: list
    seqs: list            # string beralignment, panjang sama
    ref_index: int
    col_to_ref: list      # posisi residu referensi (1-based) tiap kolom, None bila gap
    ref_to_col: dict      # posisi referensi -> indeks kolom (0-based)

    @property
    def n_seq(self):
        return len(self.seqs)

    @property
    def length(self):
        return len(self.seqs[0])

    @property
    def ref_name(self):
        return self.names[self.ref_index]


def load_msa(path, ref_keyword=None) -> MSA:
    """Baca MSA. Referensi = sekuens pertama, atau yang headernya memuat ref_keyword."""
    rec = read_fasta(path)
    names, seqs = list(rec.keys()), list(rec.values())
    if len(seqs) < 2:
        raise ValueError("MSA butuh minimal 2 sekuens.")
    lengths = {len(s) for s in seqs}
    if len(lengths) != 1:
        raise ValueError(f"Panjang baris alignment tidak sama: {sorted(lengths)}")
    allowed = AMINO_ACIDS | set("XBZUOJ*" + GAP)
    for n, s in zip(names, seqs):
        bad = set(s) - allowed
        if bad:
            raise ValueError(f"Karakter tidak valid di '{n}': {sorted(bad)}")

    ref_index = 0
    if ref_keyword:
        matches = [i for i, n in enumerate(names) if ref_keyword.lower() in n.lower()]
        if not matches:
            raise ValueError(f"Referensi '{ref_keyword}' tidak ditemukan di header MSA.")
        ref_index = matches[0]

    # buang kolom yang seluruhnya gap
    keep = [i for i in range(len(seqs[0])) if any(s[i] != GAP for s in seqs)]
    seqs = ["".join(s[i] for i in keep) for s in seqs]

    col_to_ref, ref_to_col, pos = [], {}, 0
    for c, ch in enumerate(seqs[ref_index]):
        if ch == GAP:
            col_to_ref.append(None)
        else:
            pos += 1
            col_to_ref.append(pos)
            ref_to_col[pos] = c
    return MSA(names, seqs, ref_index, col_to_ref, ref_to_col)


def sequence_stats(msa: MSA) -> pd.DataFrame:
    rows = []
    for n, s in zip(msa.names, msa.seqs):
        gaps = s.count(GAP)
        rows.append({"Sequence": n, "Length": len(s), "Ungapped length": len(s) - gaps,
                     "Gap count": gaps, "Gap (%)": round(100 * gaps / len(s), 1)})
    return pd.DataFrame(rows)


def pairwise_identity(msa: MSA) -> pd.DataFrame:
    """Identitas pairwise = residu identik / kolom di mana KEDUA sekuens bukan gap."""
    n = msa.n_seq
    mat = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            a, b = msa.seqs[i], msa.seqs[j]
            both = [(x, y) for x, y in zip(a, b) if x != GAP and y != GAP]
            mat[i, j] = 100 * sum(x == y for x, y in both) / len(both) if both else 0.0
    return pd.DataFrame(mat, index=msa.names, columns=msa.names)
