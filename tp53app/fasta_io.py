"""Baca/tulis FASTA tanpa dependensi eksternal."""
from pathlib import Path


def read_fasta(path) -> dict:
    """Mengembalikan dict {header: sekuens}. Urutan file dipertahankan."""
    records, header, chunks = {}, None, []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(">"):
            if header is not None:
                records[header] = "".join(chunks).upper()
            header, chunks = line[1:].strip(), []
        else:
            if header is None:
                raise ValueError("File FASTA tidak valid: sekuens muncul sebelum header '>'.")
            chunks.append(line)
    if header is not None:
        records[header] = "".join(chunks).upper()
    if not records:
        raise ValueError(f"Tidak ada sekuens di {path}")
    return records


def write_fasta(records: dict, path, width: int = 60) -> None:
    lines = []
    for h, s in records.items():
        lines.append(f">{h}")
        lines += [s[i:i + width] for i in range(0, len(s), width)]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
