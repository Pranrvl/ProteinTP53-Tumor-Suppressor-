"""Membaca BLAST XML (format output 5 / XML NCBI) dengan xml.etree."""
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
from pathlib import Path

import pandas as pd


@dataclass
class Hit:
    species: str
    accession: str
    description: str
    length: int
    evalue: float
    bit_score: float
    identity_pct: float
    query_cover: float
    source_file: str = ""


def _text(node, tag, default=""):
    el = node.find(tag)
    return el.text.strip() if el is not None and el.text else default


def _species_from_def(hit_def: str) -> str:
    """Ambil nama organisme dari '... [Homo sapiens]'. Hit_def bisa berisi
    beberapa entri digabung ' >', jadi ambil kurung siku pertama."""
    m = re.search(r"\[([^\]]+)\]", hit_def)
    return m.group(1).strip() if m else "Unknown"


def _union_length(intervals) -> int:
    """Total panjang gabungan interval (1-based, inklusif) pada query."""
    total, cur_s, cur_e = 0, None, None
    for s, e in sorted(intervals):
        if cur_e is None or s > cur_e + 1:
            if cur_e is not None:
                total += cur_e - cur_s + 1
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    if cur_e is not None:
        total += cur_e - cur_s + 1
    return total


def parse_blast_xml(path) -> list:
    """Mengembalikan list Hit (satu per Hit XML, HSP digabung)."""
    root = ET.parse(path).getroot()
    hits = []
    for it in root.iter("Iteration"):
        qlen = int(_text(it, "Iteration_query-len", "0") or 0)
        for hit in it.iter("Hit"):
            hsps = list(hit.iter("Hsp"))
            if not hsps:
                continue
            best = max(hsps, key=lambda h: float(_text(h, "Hsp_bit-score", "0")))
            ident = sum(int(_text(h, "Hsp_identity", "0")) for h in hsps)
            alen = sum(int(_text(h, "Hsp_align-len", "0")) for h in hsps)
            spans = [(int(_text(h, "Hsp_query-from")), int(_text(h, "Hsp_query-to"))) for h in hsps]
            cover = 100.0 * _union_length(spans) / qlen if qlen else 0.0
            desc = _text(hit, "Hit_def")
            hits.append(Hit(
                species=_species_from_def(desc),
                accession=_text(hit, "Hit_accession") or _text(hit, "Hit_id"),
                description=desc,
                length=int(_text(hit, "Hit_len", "0") or 0),
                evalue=float(_text(best, "Hsp_evalue", "nan")),
                bit_score=float(_text(best, "Hsp_bit-score", "0")),
                identity_pct=100.0 * ident / alen if alen else 0.0,
                query_cover=min(cover, 100.0),
                source_file=Path(path).name,
            ))
    return hits


def hits_to_df(hits) -> pd.DataFrame:
    return pd.DataFrame([asdict(h) for h in hits])


def select_best_hits(hits, species_list, evalue_max=1e-10, min_cover=70.0) -> pd.DataFrame:
    """Pilih satu hit terbaik per spesies.

    Urutan keputusan (deterministik): bit score tertinggi, identitas tertinggi,
    NP_ didahulukan dari XP_, lalu accession alfabetis.
    """
    df = hits_to_df(hits)
    if df.empty:
        return df
    df = df[(df.evalue <= evalue_max) & (df.query_cover >= min_cover)].copy()
    df["refseq_rank"] = df.accession.str.startswith("NP_").map({True: 0, False: 1})
    rows = []
    for sp in species_list:
        sub = df[df.species == sp]
        if sub.empty:
            continue
        sub = sub.sort_values(["bit_score", "identity_pct", "refseq_rank", "accession"],
                              ascending=[False, False, True, True])
        rows.append(sub.iloc[0].drop("refseq_rank"))
    return pd.DataFrame(rows).reset_index(drop=True)
