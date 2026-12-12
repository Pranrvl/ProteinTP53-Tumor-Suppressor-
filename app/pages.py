"""Rendering lima tab hasil analisis di Streamlit."""
from pathlib import Path

import streamlit as st

from tp53app.config import DEFAULT_FEATURES
from tp53app.plotly_viz import (
    plotly_blast_summary,
    plotly_conservation_profile,
    plotly_feature_summary,
    plotly_pairwise_heatmap,
    render_alignment_html,
)
from tp53app.report import build_report


def render_tabs(res, logs, nim: str, nama: str, query_label: str, is_demo: bool) -> None:
    if is_demo:
        st.warning("Mode **Data Demo Sintetis** aktif (bukan sekuens TP53 nyata). Gunakan data NCBI/Clustal Omega asli untuk laporan akhir.")

    tabs = st.tabs(["Overview", "BLAST", "Alignment", "Conservation", "Downloads"])

    with tabs[0]:
        _render_overview(res, logs)
    with tabs[1]:
        _render_blast(res)
    with tabs[2]:
        _render_alignment(res)
    with tabs[3]:
        _render_conservation(res)
    with tabs[4]:
        _render_downloads(res, nim, nama, query_label)


def _render_overview(res, logs) -> None:
    cons = res.cons
    mean_id = float(cons["identity"].mean())
    n_full = int((cons["class"] == "fully conserved").sum())
    longest = max((r.length for r in res.regions), default=0)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Mean identity", f"{mean_id:.1f}%")
    c2.metric("Fully conserved", f"{n_full} col")
    c3.metric("Conserved regions", len(res.regions))
    c4.metric("Longest region", f"{longest} col")
    c5.metric("Alignment length", f"{res.msa.length} col")

    st.subheader("Ringkasan wilayah utama")
    st.dataframe(res.big_region_df, use_container_width=True, hide_index=True)

    st.subheader("Log eksekusi")
    for line in logs:
        st.text(line)


def _render_blast(res) -> None:
    if res.best_hits.empty:
        st.info("Tidak ada hit BLAST yang lolos filter E-value dan query coverage.")
        return
    st.plotly_chart(plotly_blast_summary(res.best_hits), use_container_width=True, theme=None)
    st.subheader("Best hit terpilih per spesies")
    st.dataframe(res.best_hits, use_container_width=True, hide_index=True)
    with st.expander("Semua kandidat hit dari XML BLAST"):
        st.dataframe(res.all_hits, use_container_width=True, hide_index=True)


def _render_alignment(res) -> None:
    st.subheader("Statistik per sekuens")
    st.dataframe(res.seq_stats, use_container_width=True, hide_index=True)
    st.subheader("Visualisasi Multiple Sequence Alignment")
    html_view = render_alignment_html(res.msa, res.cons, width=60)
    st.components.v1.html(html_view, height=560, scrolling=True)


def _render_conservation(res) -> None:
    st.plotly_chart(
        plotly_conservation_profile(res.cons, res.msa, DEFAULT_FEATURES, res.regions, threshold=res.settings.high_threshold),
        use_container_width=True,
        theme=None,
    )
    st.subheader("Region terkonservasi penuh (100% tanpa gap)")
    if res.regions:
        st.dataframe(res.region_df, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ditemukan region terkonservasi yang memenuhi panjang minimum.")

    st.subheader("Identity per fitur TP53")
    st.plotly_chart(plotly_feature_summary(res.feature_df), use_container_width=True, theme=None)
    st.dataframe(res.feature_df, use_container_width=True, hide_index=True)

    st.subheader("Pairwise identity heatmap")
    st.plotly_chart(plotly_pairwise_heatmap(res.pairwise), use_container_width=True, theme=None)


def _render_downloads(res, nim: str, nama: str, query_label: str) -> None:
    out_dir = Path(st.session_state["work_dir"])
    report_path = out_dir / "laporan_tp53.docx"
    build_report(res, report_path, nim=nim, nama=nama, query=query_label)

    st.download_button(
        "Unduh Laporan Word (.docx)",
        data=report_path.read_bytes(),
        file_name="laporan_tp53.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        type="primary",
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            "Conservation per column (.csv)",
            data=res.cons.to_csv(index=False).encode("utf-8"),
            file_name="conservation_per_column.csv",
            mime="text/csv",
        )
    with col2:
        st.download_button(
            "Conservation per feature (.csv)",
            data=res.feature_df.to_csv(index=False).encode("utf-8"),
            file_name="conservation_per_feature.csv",
            mime="text/csv",
        )
    with col3:
        st.download_button(
            "BLAST best hits (.csv)",
            data=res.best_hits.to_csv(index=False).encode("utf-8"),
            file_name="blast_best_hits.csv",
            mime="text/csv",
        )

    fasta_txt = "\n".join(f">{n}\n{s}" for n, s in zip(res.msa.names, res.msa.seqs)) + "\n"
    st.download_button(
        "Cleaned MSA (.fasta)",
        data=fasta_txt.encode("utf-8"),
        file_name="msa_cleaned.fasta",
        mime="text/plain",
    )
