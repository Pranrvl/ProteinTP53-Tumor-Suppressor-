"""Orkestrasi: BLAST XML + MSA FASTA -> hasil analisis (tanpa I/O laporan)."""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from . import blast_parser, conservation, msa as msa_mod, viz
from .config import BIG_REGIONS, DEFAULT_FEATURES, TARGET_SPECIES, Settings


@dataclass
class Result:
    settings: Settings
    all_hits: pd.DataFrame
    best_hits: pd.DataFrame
    msa: msa_mod.MSA
    seq_stats: pd.DataFrame
    pairwise: pd.DataFrame
    cons: pd.DataFrame
    regions: list
    region_df: pd.DataFrame
    feature_df: pd.DataFrame
    big_region_df: pd.DataFrame
    figures: dict


def run_pipeline(blast_paths, msa_path, out_dir, settings=None, ref_keyword=None,
                 features=None, species=None) -> Result:
    s = settings or Settings()
    features = features or DEFAULT_FEATURES
    species = species or TARGET_SPECIES
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)

    # 1. BLAST
    hits = []
    for p in blast_paths:
        hits += blast_parser.parse_blast_xml(p)
    best = blast_parser.select_best_hits(hits, species, s.evalue_max, s.min_query_cover)

    # 2. MSA + 3. konservasi
    m = msa_mod.load_msa(msa_path, ref_keyword)
    stats, pw = msa_mod.sequence_stats(m), msa_mod.pairwise_identity(m)
    cons = conservation.column_conservation(m, s)
    regions = conservation.conserved_regions(cons, s.min_region_len)
    feat = conservation.summarize_ranges(cons, features)
    big = conservation.summarize_ranges(cons, BIG_REGIONS, with_outside=False)

    # 4. visualisasi
    figs = {}
    if not best.empty:
        figs["blast"] = out / "fig_blast.png"
        viz.plot_blast_summary(best, figs["blast"])
    figs["profile"] = out / "fig_conservation.png"
    viz.plot_conservation_profile(cons, m, features, regions, figs["profile"])
    figs["features"] = out / "fig_features.png"
    viz.plot_feature_summary(feat, figs["features"])
    figs["heatmap"] = out / "fig_heatmap.png"
    viz.plot_pairwise_heatmap(pw, figs["heatmap"])

    # CSV pendukung
    cons.to_csv(out / "conservation_per_column.csv", index=False)
    feat.to_csv(out / "conservation_per_feature.csv", index=False)
    best.to_csv(out / "blast_best_hits.csv", index=False)

    return Result(s, blast_parser.hits_to_df(hits), best, m, stats, pw, cons, regions,
                  conservation.region_table(regions), feat, big, figs)
