"""Visualisasi dengan matplotlib (backend non-interaktif)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BLUE, GREEN, ORANGE = "#1f6fb2", "#1a9a6c", "#e08a1e"


def plot_blast_summary(best_df, path):
    d = best_df.sort_values("bit_score")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    a1.barh(d.species, d.identity_pct, color=BLUE)
    a1.set_xlabel("Percent identity (%)"); a1.set_xlim(0, 105)
    a2.barh(d.species, d.bit_score, color=GREEN)
    a2.set_xlabel("Bit score")
    for ax, col in ((a1, "identity_pct"), (a2, "bit_score")):
        for y, v in enumerate(d[col]):
            ax.text(v, y, f" {v:.1f}", va="center", fontsize=8)
    fig.suptitle("Best hit per spesies (BLASTp)", fontweight="bold")
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def plot_conservation_profile(cons, msa, features, regions, path, threshold=100.0):
    x = cons.column.to_numpy()
    fig, ax = plt.subplots(figsize=(11, 4))
    for r in regions:
        ax.axvspan(r.start_col + 1, r.end_col + 1, color=GREEN, alpha=0.15, lw=0)
    ax.plot(x, cons.identity, color="#9ab", lw=0.8, label="Identity per kolom")
    ax.plot(x, cons.smoothed, color=BLUE, lw=1.8, label="Smoothed")
    ax.axhline(threshold, color=ORANGE, ls="--", lw=0.8)
    ax.set_ylim(0, 108); ax.set_xlim(1, len(x))
    ax.set_xlabel("Kolom alignment"); ax.set_ylabel("Identity (%)")
    # pita fitur (koordinat referensi -> kolom)
    for i, (name, (a, b)) in enumerate(features.items()):
        ca = msa.ref_to_col.get(a); cb = msa.ref_to_col.get(b)
        if ca is None or cb is None:
            continue
        ax.add_patch(plt.Rectangle((ca + 1, 3 + (i % 2) * 7), cb - ca, 5,
                                   color=plt.cm.tab10(i % 10), alpha=0.75))
    ax.set_title("Profil konservasi per kolom (area hijau = region 100% identik)")
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def plot_feature_summary(feat_df, path):
    d = feat_df.iloc[::-1]
    y = np.arange(len(d)); h = 0.38
    fig, ax = plt.subplots(figsize=(9, 0.55 * len(d) + 1.6))
    ax.barh(y + h / 2, d["Mean identity (%)"], h, color=BLUE, label="Mean identity")
    ax.barh(y - h / 2, d["Fully conserved (%)"], h, color=GREEN, label="Fully conserved share")
    ax.set_yticks(y); ax.set_yticklabels(d.Feature, fontsize=8)
    ax.set_xlim(0, 105); ax.set_xlabel("Persen (%)")
    ax.set_title("Konservasi per fitur TP53", fontweight="bold"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


def plot_pairwise_heatmap(pw, path):
    labels = [n.split("|")[0] for n in pw.index]
    fig, ax = plt.subplots(figsize=(6.2, 5))
    im = ax.imshow(pw.values, cmap="YlGn", vmin=0, vmax=100)
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, rotation=35, ha="right", fontsize=8)
    ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=8)
    for i in range(len(labels)):
        for j in range(len(labels)):
            v = pw.values[i, j]
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8,
                    color="white" if v > 85 else "black")
    fig.colorbar(im, label="Identity (%)")
    ax.set_title("Pairwise percent identity", fontweight="bold")
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)
