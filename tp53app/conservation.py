"""Perhitungan konservasi residu per kolom, region, dan fitur."""
from collections import Counter
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import AMINO_ACIDS, Settings
from .msa import MSA, GAP


@dataclass
class Region:
    start_col: int   # indeks kolom 0-based, inklusif
    end_col: int
    ref_start: int   # posisi residu referensi 1-based
    ref_end: int

    @property
    def length(self):
        return self.end_col - self.start_col + 1


def classify(identity: float, has_gap: bool, s: Settings) -> str:
    if identity >= 100.0 and not has_gap:
        return "fully conserved"
    if identity >= s.high_threshold:
        return "high"
    if identity >= s.moderate_threshold:
        return "moderate"
    return "low"


def column_conservation(msa: MSA, s: Settings = Settings()) -> pd.DataFrame:
    """Identitas kolom = (jumlah residu standar terbanyak / jumlah sekuens) x 100.
    Gap tetap dihitung di penyebut, sehingga kolom bergap otomatis turun skornya."""
    rows = []
    n = msa.n_seq
    for c in range(msa.length):
        col = [seq[c] for seq in msa.seqs]
        counts = Counter(ch for ch in col if ch in AMINO_ACIDS)
        top, top_n = counts.most_common(1)[0] if counts else ("-", 0)
        n_gap = col.count(GAP)
        ident = 100.0 * top_n / n
        rows.append({
            "column": c + 1,
            "ref_pos": msa.col_to_ref[c],
            "consensus": top,
            "identity": ident,
            "n_gap": n_gap,
            "class": classify(ident, n_gap > 0, s),
        })
    df = pd.DataFrame(rows)
    df["smoothed"] = df.identity.rolling(s.smooth_window, center=True, min_periods=1).mean()
    return df


def conserved_regions(cons: pd.DataFrame, min_len: int = 5) -> list:
    """Region = >= min_len kolom berurutan 100% identik tanpa gap."""
    flag = (cons["class"] == "fully conserved").to_numpy()
    regions, start = [], None
    for i, f in enumerate(list(flag) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start >= min_len:
                regions.append(Region(start, i - 1,
                                      int(cons.ref_pos[start]), int(cons.ref_pos[i - 1])))
            start = None
    return regions


def region_table(regions) -> pd.DataFrame:
    return pd.DataFrame([{
        "No": i + 1, "Ref start": r.ref_start, "Ref end": r.ref_end,
        "Length": r.length, "Alignment columns": f"{r.start_col + 1}-{r.end_col + 1}",
    } for i, r in enumerate(regions)])


def summarize_ranges(cons: pd.DataFrame, ranges: dict, with_outside=True) -> pd.DataFrame:
    """Rerata identitas dan jumlah kolom fully conserved per rentang koordinat referensi.
    Hanya kolom yang punya posisi referensi (bukan gap pada referensi) yang dihitung."""
    ref = cons.dropna(subset=["ref_pos"]).copy()
    ref["ref_pos"] = ref.ref_pos.astype(int)
    rows, used = [], np.zeros(len(ref), dtype=bool)
    for name, (a, b) in ranges.items():
        m = ((ref.ref_pos >= a) & (ref.ref_pos <= b)).to_numpy()
        used |= m
        rows.append(_summ(name, a, b, ref[m]))
    if with_outside:
        rows.append(_summ("Di luar semua fitur", None, None, ref[~used]))
    return pd.DataFrame(rows)


def _summ(name, a, b, sub):
    n = len(sub)
    full = int((sub["class"] == "fully conserved").sum())
    return {
        "Feature": name, "Start": a, "End": b, "Residues": n,
        "Mean identity (%)": round(float(sub.identity.mean()), 1) if n else float("nan"),
        "Fully conserved": full,
        "Fully conserved (%)": round(100 * full / n, 1) if n else float("nan"),
    }
