"""Membuat laporan .docx dari objek Result."""
from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.shared import Inches, Pt

from .config import TARGET_SPECIES


def _table(doc, df, widths=None):
    t = doc.add_table(rows=1, cols=len(df.columns))
    t.style = "Table Grid"
    for i, c in enumerate(df.columns):
        cell = t.rows[0].cells[i]; cell.text = ""
        cell.paragraphs[0].add_run(str(c)).bold = True
    for _, row in df.iterrows():
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = "" if v is None else (f"{v:.3g}" if isinstance(v, float) and abs(v) < 1e-3 else str(v))
    for r in t.rows:
        for c in r.cells:
            for p in c.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
    doc.add_paragraph()
    return t


def _todo(doc, text):
    """Placeholder yang di-highlight kuning: harus Anda isi dengan analisis sendiri."""
    p = doc.add_paragraph()
    r = p.add_run(f"[TULIS ANALISIS ANDA: {text}]")
    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    r.italic = True


def _fig(doc, path, caption, width=6.2):
    doc.add_picture(str(path), width=Inches(width))
    p = doc.add_paragraph(caption); p.alignment = 1
    p.runs[0].italic = True


def _alignment_blocks(doc, res, width=60):
    m, cons = res.msa, res.cons
    mark = {"fully conserved": "*", "high": ":", "moderate": ".", "low": " "}
    labels = [n.split("|")[0][:18].ljust(18) for n in m.names]
    for start in range(0, m.length, width):
        end = min(start + width, m.length)
        ref = [p for p in m.col_to_ref[start:end] if p]
        head = f"Kolom {start + 1}-{end}" + (f" | ref {ref[0]}-{ref[-1]}" if ref else "")
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(0)
        p.add_run(head).bold = True
        lines = [f"{labels[i]} {m.seqs[i][start:end]}" for i in range(m.n_seq)]
        lines.append(f"{'Konservasi'.ljust(18)} " +
                     "".join(mark[c] for c in cons['class'][start:end]))
        q = doc.add_paragraph(); q.paragraph_format.space_after = Pt(6)
        for k, ln in enumerate(lines):
            run = q.add_run(ln + ("\n" if k < len(lines) - 1 else ""))
            run.font.name = "Courier New"; run.font.size = Pt(7.5)


def build_report(res, path, nim="", nama="", query="UniProt P04637"):
    d = Document()
    d.styles["Normal"].font.name = "Times New Roman"
    d.styles["Normal"].font.size = Pt(11)
    d.add_heading("LAPORAN HASIL & ANALISA STUDI KASUS BIOINFORMATIKA", 0)
    d.add_paragraph(f"NIM: {nim or '[isi NIM]'}\nNAMA: {nama or '[isi nama]'}")

    d.add_heading("A. Studi Kasus", 1)
    d.add_paragraph("Analisis konservasi protein TP53 (tumor suppressor) pada lima spesies mamalia "
                    "untuk mengetahui bagian protein yang dipertahankan selama evolusi.")
    _table(d, __import__("pandas").DataFrame(
        {"No": range(1, len(TARGET_SPECIES) + 1), "Organisme": TARGET_SPECIES,
         "Protein": ["TP53"] * len(TARGET_SPECIES)}))

    s = res.settings
    d.add_heading("B. Metode", 1)
    d.add_paragraph(
        f"Sekuens query: {query}. Hasil BLASTp (XML) dibaca dan satu hit terbaik per spesies dipilih "
        f"dengan syarat E-value ≤ {s.evalue_max:g} dan query coverage ≥ {s.min_query_cover:g}%, "
        "diurutkan menurut bit score, persen identitas, NP_ sebelum XP_, lalu accession. "
        "Hasil MSA (FASTA) divalidasi, kolom yang seluruhnya gap dibuang, dan setiap kolom dipetakan "
        "ke posisi residu sekuens referensi. Identitas kolom = (jumlah residu terbanyak ÷ jumlah sekuens) × 100 "
        f"dengan gap tetap dihitung di penyebut. Region terkonservasi = minimal {s.min_region_len} kolom "
        "berurutan 100% identik tanpa gap.")

    d.add_heading("C. Analisa & Penyelesaian Studi Kasus", 1)
    d.add_heading("1. BLASTp", 2)
    if not res.best_hits.empty:
        t = res.best_hits[["species", "accession", "identity_pct", "bit_score", "evalue", "query_cover"]].copy()
        t.columns = ["Spesies", "Accession", "Identity (%)", "Bit score", "E-value", "Query cover (%)"]
        t = t.round({"Identity (%)": 1, "Bit score": 1, "Query cover (%)": 1})
        _table(d, t)
        if "blast" in res.figures:
            _fig(d, res.figures["blast"], "Gambar 1. Ringkasan best hit BLASTp per spesies")
        others = res.best_hits[res.best_hits.identity_pct < 100]
        if not others.empty:
            top = others.sort_values("identity_pct", ascending=False).iloc[0]
            low = others.sort_values("identity_pct").iloc[0]
            d.add_paragraph(f"Hit non-query dengan identitas tertinggi: {top.species} ({top.identity_pct:.1f}%), "
                            f"terendah: {low.species} ({low.identity_pct:.1f}%).")
    else:
        d.add_paragraph("Tidak ada hit yang lolos filter E-value/coverage.")
    _todo(d, "apakah hasil menunjukkan homologi? Jelaskan arti query cover, percent identity, "
             "E-value, dan bit score untuk tiap spesies.")

    d.add_heading("2. Sequence Alignment", 2)
    _table(d, res.seq_stats)
    _alignment_blocks(d, res)
    d.add_paragraph("Keterangan baris Konservasi: * = 100% tanpa gap, : = ≥80%, . = ≥60%, spasi = <60%.")
    _todo(d, "bagian alignment mana yang banyak gap/variasi dan mana yang identik? Apa arti baris konsensus?")

    d.add_heading("3. Conservation", 2)
    _fig(d, res.figures["profile"], "Gambar 2. Profil konservasi per kolom alignment")
    d.add_paragraph(f"Ditemukan {len(res.regions)} region terkonservasi penuh.")
    if res.regions:
        _table(d, res.region_df)
    _fig(d, res.figures["features"], "Gambar 3. Rerata identitas per fitur", 5.8)
    _table(d, res.feature_df.drop(columns=["Start", "End"]))
    f = res.feature_df.dropna(subset=["Mean identity (%)"]).sort_values("Mean identity (%)")
    if len(f) >= 2:
        d.add_paragraph(f"Fitur paling terkonservasi: {f.iloc[-1].Feature} ({f.iloc[-1]['Mean identity (%)']}%). "
                        f"Paling bervariasi: {f.iloc[0].Feature} ({f.iloc[0]['Mean identity (%)']}%).")
    _todo(d, "hubungkan dengan fungsi biologis tiap fitur dan seleksi evolusi. Mengapa domain "
             "DNA-binding lebih konservatif?")

    d.add_heading("4. Pairwise identity", 2)
    _fig(d, res.figures["heatmap"], "Gambar 4. Heatmap identitas pairwise", 4.8)
    _todo(d, "pasangan spesies mana paling mirip/berbeda dan apakah sesuai hubungan evolusi?")

    d.add_heading("Kesimpulan", 1)
    n_full = int((res.cons["class"] == "fully conserved").sum())
    n_ref = int(res.cons.ref_pos.notna().sum())
    in_reg = sum(r.length for r in res.regions)
    d.add_paragraph(f"Dari {n_ref} residu referensi, {in_reg} residu ({100 * in_reg / n_ref:.0f}%) berada dalam "
                    f"{len(res.regions)} region identik pada seluruh {res.msa.n_seq} sekuens; total kolom "
                    f"fully conserved: {n_full} (angka region adalah batas bawah karena segmen "
                    f"<{s.min_region_len} kolom diabaikan).")
    b = res.big_region_df[["Feature", "Residues", "Fully conserved", "Fully conserved (%)", "Mean identity (%)"]]
    _table(d, b)
    _todo(d, "jawab permasalahan penelitian: bagian TP53 mana yang konservatif dan apa artinya "
             "bagi fungsi biologis protein? Bahas juga pengaruh gap pada wilayah N-terminal.")
    d.save(str(path))
