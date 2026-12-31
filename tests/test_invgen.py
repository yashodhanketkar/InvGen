import json
from datetime import date
from unittest.mock import patch

from lib.helper import num_to_inr_words
from lib.loaders import get_data, load_items_from_csv, resolve_terms_and_due
from lib.texformatter import escape_latex, format_inr


# 1. LaTeX Escaping Tests
def test_escape_latex_special_chars():
    raw = "Frontend & Backend 100% $50 #1 _test {a} ~ ^"
    escaped = escape_latex(raw)
    assert escaped == (
        r"Frontend \& Backend 100\% \$50 \#1 \_test \{a\} \textasciitilde{}"
        r" \textasciicircum{}"
    )


# 2. Indian Rupee Formatting Tests
def test_format_inr():
    assert format_inr(0) == "0.00"
    assert format_inr(850) == "850.00"
    assert format_inr(8000) == "8,000.00"
    assert format_inr(125000) == "1,25,000.00"
    assert format_inr(12345678.5) == "1,23,45,678.50"


# 3. Number to Indian Rupee Words Tests
def test_num_to_inr_words():
    assert num_to_inr_words(0) == "Zero Rupees Only"
    assert num_to_inr_words(8000) == "Eight Thousand Rupees Only"
    assert num_to_inr_words(125000) == "One Lakh Twenty Five Thousand Rupees Only"
    assert num_to_inr_words(10000000.50) == "One Crore Rupees and Fifty Paise Only"


# 4. CSV Line Items Loader Tests
def test_load_items_from_csv(tmp_path):
    csv_file = tmp_path / "items.csv"
    csv_file.write_text(
        'description,qty,rate\n"Web & API Setup",1,5000\nConsulting Hours,2.5,1200\n',
        encoding="utf-8",
    )

    rows_tex, total = load_items_from_csv(str(csv_file))
    assert total == 8000.0
    assert r"1 & Web \& API Setup & 5,000.00 & 1 & 5,000.00 \\" in rows_tex
    assert r"2 & Consulting Hours & 1,200.00 & 2.5 & 3,000.00 \\" in rows_tex
    assert r"\hline" in rows_tex


# 5. Payment Terms & Due Date Resolution Tests
def test_resolve_terms_from_json():
    inv_date = date(2026, 12, 31)

    terms, due = resolve_terms_and_due({"paymentTerms": "Immediate"}, inv_date)
    assert terms == "Immediate"
    assert due == "31 December 2026"

    terms, due = resolve_terms_and_due({"paymentTerms": "Net 15"}, inv_date)
    assert terms == "Net 15"
    assert due == "15 January 2027"

    terms, due = resolve_terms_and_due({"dueDate": "20 January 2027"}, inv_date)
    assert terms == "As per Receipt"
    assert due == "20 January 2027"


def test_resolve_terms_interactive():
    inv_date = date(2026, 12, 31)
    with patch("builtins.input", side_effect=["4", "10"]):
        terms, due = resolve_terms_and_due({}, inv_date)
        assert terms == "Net 10"
        assert due == "10 January 2027"


# 6. Full JSON + Prompt Fallback Integration Test
def test_get_data_json_with_prompt_fallback(tmp_path):
    config_file = tmp_path / "invoice.json"
    config_file.write_text(
        json.dumps(
            {
                "clientName": "Test Corp",
                "paymentTerms": "Net 30",
            }
        ),
        encoding="utf-8",
    )

    mock_inputs = [
        "31 December 2026",
        "Test City",
        "Test State",
        "N/A",
    ]
    with patch("builtins.input", side_effect=mock_inputs):
        data = get_data(8000.0, config_path=str(config_file))

    assert data["clientName"] == "Test Corp"
    assert data["paymentTerms"] == "Net 30"
    assert data["dueDate"] == "30 January 2027"
    assert data["clientAddress"] == "Test City"
    assert data["totalAmount"] == "8,000.00"
    assert data["amountWords"] == "Eight Thousand Rupees Only"
    assert data["invNum"].startswith("INV-2026-")
