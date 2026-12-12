# Analisis Konservasi Protein TP53 (Python + Streamlit)

Pipeline modular: **BLAST XML → pilih best hit → MSA FASTA → konservasi residu → grafik interaktif → laporan .docx**.

## Struktur
| Modul | Tugas |
|---|---|
| `tp53app/fasta_io.py` | baca/tulis FASTA |
| `tp53app/blast_parser.py` | baca BLAST XML, seleksi best hit per spesies |
| `tp53app/msa.py` | validasi MSA, peta kolom→residu referensi, identitas pairwise |
| `tp53app/conservation.py` | konservasi per kolom, region, ringkasan fitur |
| `tp53app/viz.py` | grafik statis untuk laporan Word (matplotlib) |
| `tp53app/plotly_viz.py` | grafik interaktif (Plotly) & viewer alignment HTML |
| `tp53app/report.py` | laporan Word otomatis (`.docx`) |
| `tp53app/pipeline.py` | menyambung semua modul |
| `app/pages.py`, `app/state.py` | lapisan UI Streamlit (5 tab + session state) |
| `streamlit_app.py` | antarmuka web Streamlit |
| `main.py` | antarmuka CLI |

## Cara pakai

### 1. Aplikasi Web (Streamlit)
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Di sidebar, Anda bisa klik **Load demo** untuk mencoba dengan data sintetis, atau unggah file **BLAST XML** dan **MSA FASTA** nyata lalu klik **Run**.

### 2. CLI
```bash
# 1) Ambil data nyata (lihat langkah di bawah), taruh di folder data/
python main.py --blast data/blast_*.xml --msa data/msa.fasta --nim 412xxxxxx --nama "Nama Anda"
# Uji cepat dengan data sintetis (BUKAN TP53 asli):
python main.py --demo
```

## Mengambil data nyata
1. UniProt **P04637** → unduh FASTA.
2. NCBI BLASTp, database `refseq_protein`, batasi **Organism** per spesies (5 kali jalan, atau 1 kali tanpa batas lalu filter). Download → **XML**.
3. Unduh sekuens 5 protein (`NP_`/`XP_` best hit) → gabung dalam 1 FASTA, beri header `Spesies|Accession`, **Homo sapiens di urutan pertama**.
4. Clustal Omega (EBI) → output format **FASTA (Pearson)** → simpan `data/msa.fasta`.

Hasil di folder `output/`: gambar PNG, CSV, dan `laporan_tp53.docx`.
Bagian kuning `[TULIS ANALISIS ANDA ...]` di laporan harus Anda isi dengan interpretasi sendiri.
