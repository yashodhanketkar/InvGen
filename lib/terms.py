from datetime import date, timedelta
from typing import Any

from lib.helper import prompt


def calculated_terms_due(
    preset_terms: str, preset_due: str, inv_date_obj: date
) -> tuple[str, str]:
    print(f"Payment Terms: {preset_terms} (from JSON)")
    if preset_due:
        print(f"Due Date: {preset_due} (from JSON)")
        return preset_terms, preset_due

    lower = preset_terms.lower()
    if lower == "immediate":
        return "Immediate", inv_date_obj.strftime("%d %B %Y")
    if lower.startswith("net "):
        days_part = lower.replace("net ", "").strip()
        if days_part.isdigit():
            due = inv_date_obj + timedelta(days=int(days_part))
            return f"Net {days_part}", due.strftime("%d %B %Y")

    due_str = prompt(
        "Enter Due Date",
        (inv_date_obj + timedelta(days=7)).strftime("%d %B %Y"),
    )
    return preset_terms, due_str


def calculated_terms_due_formatted(choice: str, inv_date_obj: date) -> tuple[str, str]:
    match choice:
        case "1":
            return "Immediate", inv_date_obj.strftime("%d %B %Y")
        case "2":
            due = inv_date_obj + timedelta(days=15)
            return "Net 15", due.strftime("%d %B %Y")
        case "3":
            due = inv_date_obj + timedelta(days=30)
            return "Net 30", due.strftime("%d %B %Y")
        case "4":
            days_str = prompt("Enter number of days (e.g., 7, 45, 60)", "7")
            days = int(days_str) if days_str.isdigit() else 7
            due = inv_date_obj + timedelta(days=days)
            return f"Net {days}", due.strftime("%d %B %Y")
        case _:
            custom_due = prompt(
                "Enter Custom Due Date",
                (inv_date_obj + timedelta(days=7)).strftime("%d %B %Y"),
            )
            return "As per Receipt", custom_due


def resolve_terms_and_due(
    preset: dict[str, Any], inv_date_obj: date
) -> tuple[str, str]:
    """Resolves paymentTerms and dueDate from JSON if given, otherwise prompts interactively."""
    preset_terms = str(preset.get("paymentTerms", "")).strip()
    preset_due = str(preset.get("dueDate", "")).strip()

    if preset_terms:
        return calculated_terms_due(preset_terms, preset_due, inv_date_obj)

    if preset_due:
        print(f"Due Date: {preset_due} (from JSON)")
        return "As per Receipt", preset_due

    print("\nSelect Payment Terms:")
    print("  1. Immediate (Due on Invoice Date)")
    print("  2. Net 15 (15 days)")
    print("  3. Net 30 (30 days)")
    print("  4. Net X (Custom number of days, e.g. Net 7, Net 45)")
    print("  5. Custom Due Date (Sets terms to 'As per Receipt')")

    choice = prompt("Choose option (1-5)", "1")

    return calculated_terms_due_formatted(choice, inv_date_obj)
