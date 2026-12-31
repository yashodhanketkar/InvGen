import csv
import json
import os
import secrets
from datetime import date, datetime, timedelta
from typing import Any

from .helper import num_to_inr_words
from .texformatter import escape_latex, format_inr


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


def prompt(label: str, default: str = "") -> str:
    """Get invoice information from the user"""

    suffix = f" [{default}]" if default else ""
    val = input(f"{label}{suffix}: ").strip()

    return val if val else default


def get_or_prompt(
    preset: dict[str, Any], key: str, label: str, default: str = ""
) -> str:
    """Returns value from preset JSON if present and non-empty, otherwise prompts user."""
    val = str(preset.get(key, "")).strip()
    if val:
        print(f"{label}: {val} (from JSON)")
        return val
    return prompt(label, default)


def resolve_terms_and_due(
    preset: dict[str, Any], inv_date_obj: date
) -> tuple[str, str]:
    """Resolves paymentTerms and dueDate from JSON if given, otherwise prompts interactively."""
    preset_terms = str(preset.get("paymentTerms", "")).strip()
    preset_due = str(preset.get("dueDate", "")).strip()

    if preset_terms:
        print(f"Payment Terms: {preset_terms} (from JSON)")
        if preset_due:
            print(f"Due Date: {preset_due} (from JSON)")
            return preset_terms, preset_due

        # Auto-compute dueDate from preset_terms (e.g., "Immediate", "Net 15", "Net 45")
        lower = preset_terms.lower()
        if lower == "immediate":
            return "Immediate", inv_date_obj.strftime("%d %B %Y")
        if lower.startswith("net "):
            days_part = lower.replace("net ", "").strip()
            if days_part.isdigit():
                due = inv_date_obj + timedelta(days=int(days_part))
                return f"Net {days_part}", due.strftime("%d %B %Y")

        # Fallback if custom terms label was provided in JSON without dueDate
        due_str = prompt(
            "Enter Due Date",
            (inv_date_obj + timedelta(days=7)).strftime("%d %B %Y"),
        )
        return preset_terms, due_str

    if preset_due:
        print(f"Due Date: {preset_due} (from JSON)")
        return "As per Receipt", preset_due

    # Neither provided in JSON -> run interactive selector
    print("\nSelect Payment Terms:")
    print("  1. Immediate (Due on Invoice Date)")
    print("  2. Net 15 (15 days)")
    print("  3. Net 30 (30 days)")
    print("  4. Net X (Custom number of days, e.g. Net 7, Net 45)")
    print("  5. Custom Due Date (Sets terms to 'As per Receipt')")

    choice = prompt("Choose option (1-5)", "1")

    if choice == "1":
        return "Immediate", inv_date_obj.strftime("%d %B %Y")
    elif choice == "2":
        due = inv_date_obj + timedelta(days=15)
        return "Net 15", due.strftime("%d %B %Y")
    elif choice == "3":
        due = inv_date_obj + timedelta(days=30)
        return "Net 30", due.strftime("%d %B %Y")
    elif choice == "4":
        days_str = prompt("Enter number of days (e.g., 7, 45, 60)", "7")
        days = int(days_str) if days_str.isdigit() else 7
        due = inv_date_obj + timedelta(days=days)
        return f"Net {days}", due.strftime("%d %B %Y")
    else:
        custom_due = prompt(
            "Enter Custom Due Date",
            (inv_date_obj + timedelta(days=7)).strftime("%d %B %Y"),
        )
        return "As per Receipt", custom_due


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

    inv_num = str(preset.get("invNum", "")).strip() or (
        f"INV-{today.strftime('%Y')}-{secrets.token_hex(2).upper()}"
    )
    if "invNum" in preset and preset["invNum"]:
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
