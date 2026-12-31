import csv
import json
import os
import secrets
from datetime import date, datetime
from typing import Any

from lib.helper import num_to_inr_words, prompt
from lib.terms import resolve_terms_and_due
from lib.texformatter import escape_latex, format_inr


def load_items_from_csv(csv_path: str) -> tuple[str, float]:
    """Reads items.csv and returns (latex_table_rows, total_amount)."""

    rows_latex = []
    total = 0.0

    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            desc = escape_latex(row["description"].strip())
            qty = float(row["qty"])
            rate = float(row["rate"])
            line_total = qty * rate
            total += line_total

            qty_str = f"{int(qty)}" if qty.is_integer() else f"{qty:g}"

            rows_latex.append(
                f"{idx} & {desc} & {format_inr(rate)} & {qty_str} &"
                f" {format_inr(line_total)} \\\\"
            )

    return "\n    \\hline\n    ".join(rows_latex), total


def get_or_prompt(
    preset: dict[str, Any], key: str, label: str, default: str = ""
) -> str:
    """Returns value from preset JSON if present and non-empty, otherwise prompts user."""
    val = str(preset.get(key, "")).strip()
    if val:
        print(f"{label}: {val} (from JSON)")
        return val
    return prompt(label, default)


def get_data(
    total_amount: Any, config_path: str = "data/invoice.json"
) -> dict[str, Any]:
    """Setup invoice information from optional JSON config, prompting for any missing fields."""

    today = date.today()
    preset: dict[str, Any] = {}

    if config_path and os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            preset = json.load(f)
        print(f"Loaded preset details from {config_path}")

    print("\n--- Client & Invoice Details (Missing fields will be prompted) ---")

    raw_inv_num = str(preset.get("invNum", "")).strip()
    inv_num = (
        raw_inv_num or f"INV-{today.strftime('%Y')}-{secrets.token_hex(4).upper()}"
    )
    if raw_inv_num:
        print(f"Invoice Number: {inv_num} (from JSON)")

    inv_date_str = get_or_prompt(
        preset, "invDate", "Invoice Date", today.strftime("%d %B %Y")
    )
    try:
        inv_date_obj = datetime.strptime(inv_date_str, "%d %B %Y").date()
    except ValueError:
        inv_date_obj = today

    payment_terms, due_date_str = resolve_terms_and_due(preset, inv_date_obj)

    return {
        "invNum": inv_num,
        "invDate": inv_date_str,
        "paymentTerms": payment_terms,
        "dueDate": due_date_str,
        "clientName": get_or_prompt(
            preset, "clientName", "Client Company Name", "Self"
        ),
        "clientAddress": get_or_prompt(
            preset, "clientAddress", "Client Address", "Panvel, Maharashtra"
        ),
        "clientState": get_or_prompt(
            preset, "clientState", "Place of Supply (State)", "Maharashtra"
        ),
        "clientGST": get_or_prompt(preset, "clientGST", "Client GSTIN", "N/A"),
        "totalAmount": format_inr(total_amount),
        "amountWords": num_to_inr_words(total_amount),
    }
