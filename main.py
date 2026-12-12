"""Titik masuk CLI.

Contoh:
  python main.py --blast data/blast_*.xml --msa data/msa.fasta --nim 412... --nama "Nama Anda"
  python main.py --demo
"""
import argparse
import glob
from pathlib import Path

from tp53app.config import Settings
from tp53app.pipeline import run_pipeline
from tp53app.report import build_report


def main():
    ap = argparse.ArgumentParser(description="Analisis konservasi TP53")
    ap.add_argument("--blast", nargs="+", help="satu/lebih file BLAST XML (boleh wildcard)")
    ap.add_argument("--msa", help="file MSA FASTA (hasil Clustal Omega, format FASTA)")
    ap.add_argument("--ref", default=None, help="kata kunci header sekuens referensi (default: sekuens pertama)")
    ap.add_argument("--out", default="output", help="folder keluaran")
    ap.add_argument("--nim", default=""); ap.add_argument("--nama", default="")
    ap.add_argument("--evalue", type=float, default=1e-10)
    ap.add_argument("--min-cover", type=float, default=70.0)
    ap.add_argument("--min-region", type=int, default=5)
    ap.add_argument("--demo", action="store_true", help="pakai data DEMO sintetis (bukan data nyata!)")
    a = ap.parse_args()

    if a.demo:
        from tests.make_demo_data import make
        make("data")
        a.blast, a.msa = ["data/demo_blast.xml"], "data/demo_msa.fasta"
    if not a.blast or not a.msa:
        ap.error("Butuh --blast dan --msa (atau pakai --demo)")
    blast = [p for pat in a.blast for p in sorted(glob.glob(pat))]
    s = Settings(evalue_max=a.evalue, min_query_cover=a.min_cover, min_region_len=a.min_region)
    res = run_pipeline(blast, a.msa, a.out, s, a.ref)
    report = Path(a.out) / "laporan_tp53.docx"
    build_report(res, report, a.nim, a.nama)
    print(f"Selesai. Laporan: {report}\nGambar & CSV ada di folder: {a.out}/")


if __name__ == "__main__":
    main()
