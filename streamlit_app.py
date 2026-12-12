"""Entry point aplikasi web Streamlit untuk analisis konservasi TP53."""
import tempfile
from pathlib import Path

import streamlit as st

from app.pages import render_tabs
from app.state import init_state, reset_state
from app.theme import inject_apple_theme, render_hero
from tests.make_demo_data import make as make_demo
from tp53app.config import Settings, TARGET_SPECIES
from tp53app.pipeline import run_pipeline

st.set_page_config(page_title="TP53 Conservation Lab", layout="wide")
init_state()
inject_apple_theme()

render_hero(
    "Analisis Konservasi Protein TP53",
    "Pipeline modular: BLAST XML → Best Hit Selection → MSA → Konservasi Residu → Visualisasi & Laporan Word",
    eyebrow="TP53 Conservation Lab",
)

with st.sidebar:
    st.header("Konfigurasi")
    source = st.radio("Data source", ["Uploaded files", "Demo data (sintetis)"])
    blast_files = []
    msa_file = None
    if source == "Uploaded files":
        blast_files = st.file_uploader("File BLAST XML (bisa lebih dari satu)", type=["xml"], accept_multiple_files=True)
        msa_file = st.file_uploader("File MSA FASTA (Clustal Omega)", type=["fasta", "fa", "aln"])

    with st.expander("Advanced settings"):
        ref_keyword = st.text_input("Reference sequence keyword", value="Homo sapiens")
        evalue_max = st.number_input("E-value max", value=1e-10, format="%.1e")
        min_cover = st.slider("Min query coverage (%)", 0, 100, 70)
        high_thresh = st.slider("High conservation threshold (%)", 50, 100, 80)
        min_region = st.number_input("Min conserved region length", min_value=2, max_value=50, value=5)
        smooth_win = st.number_input("Smoothing window", min_value=1, max_value=25, value=5)

    nim, nama, query_label = "", "", "UniProt P04637"

    c_run, c_demo, c_reset = st.columns(3)
    run_clicked = c_run.button("Run", type="primary", use_container_width=True)
    demo_clicked = c_demo.button("Load demo", use_container_width=True)
    reset_clicked = c_reset.button("Reset", use_container_width=True)

if reset_clicked:
    reset_state()
    st.rerun()

if run_clicked or demo_clicked:
    use_demo = demo_clicked or (source == "Demo data (sintetis)")
    work_dir = Path(tempfile.mkdtemp(prefix="tp53_ui_"))
    logs = []
    try:
        if use_demo:
            data_dir = work_dir / "data"
            make_demo(data_dir)
            blast_paths = [str(data_dir / "demo_blast.xml")]
            msa_path = str(data_dir / "demo_msa.fasta")
            logs.append("[1/4] Memuat data demo sintetis...")
        else:
            if not blast_files or not msa_file:
                st.error("Mohon unggah minimal 1 file BLAST XML dan 1 file MSA FASTA.")
                st.stop()
            data_dir = work_dir / "uploads"
            data_dir.mkdir(parents=True, exist_ok=True)
            blast_paths = []
            for bf in blast_files:
                p = data_dir / bf.name
                p.write_bytes(bf.getvalue())
                blast_paths.append(str(p))
            msa_p = data_dir / msa_file.name
            msa_p.write_bytes(msa_file.getvalue())
            msa_path = str(msa_p)
            logs.append(f"[1/4] Membaca {len(blast_paths)} file BLAST XML dan MSA {msa_file.name}...")

        settings = Settings(
            evalue_max=float(evalue_max),
            min_query_cover=float(min_cover),
            min_region_len=int(min_region),
            high_threshold=float(high_thresh),
            smooth_window=int(smooth_win),
        )
        logs.append("[2/4] Menjalankan seleksi best hit, validasi MSA, dan perhitungan konservasi...")
        res = run_pipeline(
            blast_paths=blast_paths,
            msa_path=msa_path,
            out_dir=work_dir / "output",
            settings=settings,
            ref_keyword=ref_keyword.strip() or None,
            species=TARGET_SPECIES,
        )
        logs.append(f"[3/4] Selesai memetakan {res.msa.n_seq} sekuens ({res.msa.length} kolom).")
        logs.append("[4/4] Grafik & tabel siap ditampilkan.")

        st.session_state["result"] = res
        st.session_state["run_logs"] = logs
        st.session_state["run_mode"] = "demo" if use_demo else "upload"
        st.session_state["work_dir"] = str(work_dir)
    except Exception as exc:
        st.error(f"Gagal menjalankan analisis: {exc}")

if st.session_state["result"] is not None:
    render_tabs(
        st.session_state["result"],
        st.session_state["run_logs"],
        nim=nim,
        nama=nama,
        query_label=query_label,
        is_demo=(st.session_state["run_mode"] == "demo"),
    )
else:
    st.info("Pilih **Load demo** di sidebar untuk mencoba aplikasi secara instan, atau unggah file BLAST XML & MSA FASTA Anda lalu klik **Run**.")
