"""Pengaturan default. Ubah di sini, bukan di dalam logika program."""
from dataclasses import dataclass

TARGET_SPECIES = [
    "Homo sapiens",
    "Pan troglodytes",
    "Mus musculus",
    "Rattus norvegicus",
    "Bos taurus",
]

# Fitur TP53 manusia (UniProt P04637), koordinat residu 1-based.
# PERIKSA kembali dengan halaman UniProt P04637 -> "Family & Domains"
# sebelum dipakai di laporan; Anda boleh menambah/mengubah baris ini.
DEFAULT_FEATURES = {
    "Transactivation domain (1-61)": (1, 61),
    "Proline-rich region (64-92)": (64, 92),
    "DNA-binding domain (102-292)": (102, 292),
    "Nuclear localization signal (305-322)": (305, 322),
    "Oligomerization (325-356)": (325, 356),
    "Nuclear export signal (339-350)": (339, 350),
    "C-terminal regulatory (357-393)": (357, 393),
}

# Pembagian wilayah besar untuk ringkasan kesimpulan.
BIG_REGIONS = {
    "N-terminal": (1, 101),
    "Pusat (DNA-binding)": (102, 292),
    "C-terminal": (293, 393),
}

AMINO_ACIDS = set("ACDEFGHIKLMNPQRSTVWY")


@dataclass
class Settings:
    evalue_max: float = 1e-10
    min_query_cover: float = 70.0   # persen
    min_region_len: int = 5         # kolom berurutan 100% tanpa gap
    high_threshold: float = 80.0
    moderate_threshold: float = 60.0
    smooth_window: int = 5
