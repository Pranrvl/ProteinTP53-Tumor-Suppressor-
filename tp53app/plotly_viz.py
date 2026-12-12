"""Visualisasi interaktif (Plotly) dan viewer alignment HTML untuk antarmuka web."""
import html

import plotly.graph_objects as go
from plotly.subplots import make_subplots

BLUE = "#0071E3"
GREEN = "#28CD41"
ORANGE = "#FF9F0A"
_APPLE_FONT = "-apple-system, BlinkMacSystemFont, SF Pro Text, Inter, sans-serif"

_RESIDUE_COLORS = {
    **{aa: "#ffd166" for aa in "AVILMFYW"},   # hydrophobic
    **{aa: "#8ecae6" for aa in "STNQ"},       # polar
    **{aa: "#ff9999" for aa in "DE"},         # acidic
    **{aa: "#95d5b2" for aa in "KRH"},        # basic
    **{aa: "#cdb4db" for aa in "CGP"},        # special
    "-": "#f1f3f5",                           # gap
}

_CLASS_COLORS = {
    "fully conserved": ("*", "#1a9a6c", "#ffffff"),
    "high": (":", "#4ea8de", "#ffffff"),
    "moderate": (".", "#f9c74f", "#212529"),
    "low": (" ", "#f8961e", "#ffffff"),
}


def plotly_blast_summary(best_df) -> go.Figure:
    d = best_df.sort_values("bit_score")
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True,
                        subplot_titles=("Percent identity (%)", "Bit score"))
    fig.add_trace(
        go.Bar(y=d["species"], x=d["identity_pct"], orientation="h",
               name="Percent identity", marker_color=BLUE,
               text=[f"{v:.1f}%" for v in d["identity_pct"]], textposition="outside"),
        row=1, col=1,
    )
    fig.add_trace(
        go.Bar(y=d["species"], x=d["bit_score"], orientation="h",
               name="Bit score", marker_color=GREEN,
               text=[f"{v:.1f}" for v in d["bit_score"]], textposition="outside"),
        row=1, col=2,
    )
    fig.update_xaxes(range=[0, 112], row=1, col=1)
    fig.update_layout(
        template="plotly_white",
        title="Selected hits per species (BLASTp)",
        height=max(300, 55 * len(d) + 120),
        margin=dict(l=20, r=30, t=60, b=30),
        paper_bgcolor="rgba(255,255,255,0.86)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family=_APPLE_FONT, color="#1D1D1F"),
        legend=dict(orientation="h", yanchor="bottom", y=1.08, xanchor="right", x=1),
    )
    return fig


def plotly_conservation_profile(cons, msa, features, regions, threshold=100.0) -> go.Figure:
    fig = go.Figure()

    for idx, r in enumerate(regions):
        fig.add_vrect(
            x0=r.start_col + 1, x1=r.end_col + 1,
            fillcolor=GREEN, opacity=0.14, line_width=0,
            annotation_text=f"R{idx + 1}" if idx < 5 else None,
            annotation_position="top left",
        )

    fig.add_trace(go.Scatter(
        x=cons["column"], y=cons["identity"],
        mode="lines", name="Percent identity",
        line=dict(color="#9aa8b8", width=1),
        hovertemplate="Kolom %{x}<br>Ref: %{customdata[0]}<br>Identitas: %{y:.1f}%<extra></extra>",
        customdata=cons[["ref_pos"]].fillna("-").to_numpy(),
    ))
    fig.add_trace(go.Scatter(
        x=cons["column"], y=cons["smoothed"],
        mode="lines", name="Smoothed",
        line=dict(color=BLUE, width=2.2),
    ))
    fig.add_hline(y=threshold, line_dash="dash", line_color=ORANGE,
                  annotation_text=f"Threshold {threshold:.0f}%",
                  annotation_position="bottom right")

    palette = ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51", "#457b9d", "#6d597a"]
    for i, (name, (a, b)) in enumerate(features.items()):
        ca = msa.ref_to_col.get(a)
        cb = msa.ref_to_col.get(b)
        if ca is None or cb is None:
            continue
        y0 = 2 + (i % 2) * 6
        fig.add_shape(
            type="rect", x0=ca + 1, x1=cb + 1, y0=y0, y1=y0 + 4.5,
            fillcolor=palette[i % len(palette)], opacity=0.75, line_width=0,
        )
        fig.add_trace(go.Scatter(
            x=[(ca + cb) / 2 + 1], y=[y0 + 2.25],
            mode="markers", marker=dict(size=6, opacity=0),
            name=name, showlegend=False,
            hovertemplate=f"{name}<br>Kolom {ca + 1}-{cb + 1}<extra></extra>",
        ))

    fig.update_layout(
        template="plotly_white",
        title="Per-column percent identity",
        xaxis_title="Alignment column",
        yaxis_title="Percent identity (%)",
        yaxis=dict(range=[0, 108], gridcolor="rgba(0,0,0,0.06)"),
        xaxis=dict(gridcolor="rgba(0,0,0,0.06)"),
        height=420,
        margin=dict(l=20, r=20, t=50, b=30),
        paper_bgcolor="rgba(255,255,255,0.86)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family=_APPLE_FONT, color="#1D1D1F"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def plotly_feature_summary(feat_df) -> go.Figure:
    d = feat_df.iloc[::-1]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=d["Feature"], x=d["Mean identity (%)"],
        orientation="h", name="Mean identity", marker_color=BLUE,
        text=[f"{v:.1f}%" if v == v else "-" for v in d["Mean identity (%)"]],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        y=d["Feature"], x=d["Fully conserved (%)"],
        orientation="h", name="Fully conserved share", marker_color=GREEN,
        text=[f"{v:.1f}%" if v == v else "-" for v in d["Fully conserved (%)"]],
        textposition="outside",
    ))
    fig.update_layout(
        template="plotly_white",
        barmode="group",
        title="Mean identity per annotated feature",
        xaxis=dict(title="Percent identity (%)", range=[0, 115], gridcolor="rgba(0,0,0,0.06)"),
        height=max(320, 48 * len(d) + 120),
        margin=dict(l=20, r=30, t=50, b=30),
        paper_bgcolor="rgba(255,255,255,0.86)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family=_APPLE_FONT, color="#1D1D1F"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def plotly_pairwise_heatmap(pw) -> go.Figure:
    labels = [n.split("|")[0] for n in pw.index]
    fig = go.Figure(data=go.Heatmap(
        z=pw.values,
        x=labels,
        y=labels,
        colorscale="YlGn",
        zmin=0,
        zmax=100,
        text=[[f"{v:.1f}" for v in row] for row in pw.values],
        texttemplate="%{text}",
        colorbar=dict(title="Identity (%)"),
    ))
    fig.update_layout(
        template="plotly_white",
        title="Pairwise percent identity",
        height=430,
        margin=dict(l=20, r=20, t=50, b=30),
        paper_bgcolor="rgba(255,255,255,0.86)",
        plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family=_APPLE_FONT, color="#1D1D1F"),
        yaxis=dict(autorange="reversed"),
    )
    return fig


def render_alignment_html(msa, cons, width: int = 60) -> str:
    """Render HTML berwarna untuk alignment per blok kolom."""
    legend = (
        "<div style='background:#FFFFFF;color:#1D1D1F;padding:14px;border-radius:14px;"
        "border:1px solid rgba(0,0,0,0.08);font-family:-apple-system,BlinkMacSystemFont,Inter,sans-serif;'>"
        "<div style='font-family:monospace;font-size:12px;margin-bottom:10px;'>"
        "<b>Residue properties:</b> "
        "<span style='background:#ffd166;padding:1px 5px;'>hydrophobic</span> "
        "<span style='background:#8ecae6;padding:1px 5px;'>polar</span> "
        "<span style='background:#ff9999;padding:1px 5px;'>acidic</span> "
        "<span style='background:#95d5b2;padding:1px 5px;'>basic</span> "
        "<span style='background:#cdb4db;padding:1px 5px;'>special</span> "
        "<span style='background:#f1f3f5;padding:1px 5px;'>gap</span><br>"
        "<b>Conservation classes:</b> "
        "<span style='background:#1a9a6c;color:#fff;padding:1px 5px;'>* fully conserved</span> "
        "<span style='background:#4ea8de;color:#fff;padding:1px 5px;'>: high</span> "
        "<span style='background:#f9c74f;color:#212529;padding:1px 5px;'>. moderate</span> "
        "<span style='background:#f8961e;color:#fff;padding:1px 5px;'>low/gapped</span>"
        "</div>"
    )
    blocks = [legend]
    for start in range(0, msa.length, width):
        end = min(start + width, msa.length)
        refs = [p for p in msa.col_to_ref[start:end] if p is not None]
        ref_txt = f" | reference {refs[0]}-{refs[-1]}" if refs else ""
        rows = [f"<div style='font-weight:bold;margin:8px 0 4px;'>Columns {start + 1}-{end}{ref_txt}</div>"]
        rows.append("<table style='border-collapse:collapse;font-family:monospace;font-size:12px;'>")
        for name, seq in zip(msa.names, msa.seqs):
            label = html.escape(name[:26].ljust(26))
            cells = "".join(
                f"<td style='background:{_RESIDUE_COLORS.get(ch, '#e9ecef')};padding:1px 2px;text-align:center;'>{html.escape(ch)}</td>"
                for ch in seq[start:end]
            )
            rows.append(f"<tr><td style='padding-right:10px;white-space:pre;'>{label}</td>{cells}</tr>")

        cons_cells = "".join(
            f"<td style='background:#e9ecef;padding:1px 2px;text-align:center;font-weight:bold;'>{html.escape(ch)}</td>"
            for ch in cons["consensus"].iloc[start:end]
        )
        rows.append(f"<tr><td style='padding-right:10px;font-weight:bold;'>Consensus</td>{cons_cells}</tr>")

        id_cells = ""
        for cls in cons["class"].iloc[start:end]:
            sym, bg, fg = _CLASS_COLORS.get(cls, (" ", "#f8961e", "#fff"))
            id_cells += f"<td style='background:{bg};color:{fg};padding:1px 2px;text-align:center;'>{sym}</td>"
        rows.append(f"<tr><td style='padding-right:10px;font-weight:bold;'>Identity</td>{id_cells}</tr>")
        rows.append("</table>")
        blocks.append("".join(rows))
    blocks.append("</div>")
    return "".join(blocks)
