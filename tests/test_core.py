import pytest
from tp53app import blast_parser, conservation, msa as msa_mod
from tp53app.config import Settings
from tp53app.fasta_io import write_fasta
from tests.make_demo_data import make


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    d = tmp_path_factory.mktemp("demo"); make(d)
    return d


def test_best_hit_prefers_np_and_bitscore(demo):
    hits = blast_parser.parse_blast_xml(demo / "demo_blast.xml")
    best = blast_parser.select_best_hits(hits, ["Mus musculus"], 1e-10, 70)
    assert best.iloc[0].accession.startswith("NP_")


def test_column_identity_and_gap_in_denominator(tmp_path):
    write_fasta({"a": "AAC-", "b": "AAC-", "c": "ATCW", "d": "AGC-"}, tmp_path / "m.fa")
    m = msa_mod.load_msa(tmp_path / "m.fa")
    c = conservation.column_conservation(m, Settings())
    assert list(c.identity) == [100.0, 50.0, 100.0, 25.0]      # kolom 4: 1 residu dari 4
    assert c["class"][0] == "fully conserved" and c["class"][3] == "low"


def test_regions_min_length(tmp_path):
    write_fasta({"a": "AAAAAXA", "b": "AAAAAYA"}, tmp_path / "m.fa")
    c = conservation.column_conservation(msa_mod.load_msa(tmp_path / "m.fa"))
    r = conservation.conserved_regions(c, 5)
    assert len(r) == 1 and (r[0].ref_start, r[0].ref_end) == (1, 5)


def test_unequal_length_rejected(tmp_path):
    write_fasta({"a": "AAA", "b": "AA"}, tmp_path / "m.fa")
    with pytest.raises(ValueError):
        msa_mod.load_msa(tmp_path / "m.fa")


def test_dbd_more_conserved_in_demo(demo):
    m = msa_mod.load_msa(demo / "demo_msa.fasta")
    c = conservation.column_conservation(m)
    f = conservation.summarize_ranges(c, {"DBD": (102, 292), "N": (1, 61)})
    assert f.iloc[0]["Mean identity (%)"] > f.iloc[1]["Mean identity (%)"]
