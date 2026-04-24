from pathlib import Path

from src.coo_parser import COOParser


def test_parser_extracts_expected_fields() -> None:
    parser = COOParser(Path("coo_extractor_app/config/extraction_patterns.yaml"))
    text = """
    Exporter: ACME Exports Ltd
    Invoice No: INV-2026-001
    Country of Origin: Vietnam

    Description of Goods: Cotton T-Shirts
    HS Code: 6109.10
    """

    rows, note = parser.parse(text)

    assert len(rows) == 1
    assert rows[0]["Exporter"] == "ACME Exports Ltd"
    assert rows[0]["Invoice No"] == "INV-2026-001"
    assert rows[0]["Country of Origin"] == "Vietnam"
    assert "6109.10" in rows[0]["HS Code"]
    assert "Cotton T-Shirts" in rows[0]["Description of Goods"]
    assert note is None


def test_parser_item_level_rows() -> None:
    parser = COOParser(Path("coo_extractor_app/config/extraction_patterns.yaml"))
    text = """
    Exporter: ACME Exports Ltd
    Invoice No: INV-2026-001
    Country of Origin: Thailand

    1 6109.10 Cotton T-Shirts
    2 6203.42 Men's Trousers
    """

    rows, _ = parser.parse(text)
    assert len(rows) == 2
    assert rows[0]["HS Code"] == "6109.10"
    assert rows[1]["HS Code"] == "6203.42"
