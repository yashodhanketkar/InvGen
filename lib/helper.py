from lib.constants import ONES, TENS


def num_to_inr_words(amount: float) -> str:
    """Converts a numeric amount into Indian Rupee words (Crore/Lakh/Thousand)."""

    rupees = int(amount)
    paise = round((amount - rupees) * 100)

    if rupees == 0:
        words = "Zero"
    else:
        parts = []
        crores = rupees // 10000000
        rupees %= 10000000
        lakhs = rupees // 100000
        rupees %= 100000
        thousands = rupees // 1000
        rupees %= 1000

        if crores:
            parts.append(f"{three_digits(crores)} Crore")
        if lakhs:
            parts.append(f"{two_digits(lakhs)} Lakh")
        if thousands:
            parts.append(f"{two_digits(thousands)} Thousand")
        if rupees:
            parts.append(three_digits(rupees))
        words = " ".join(parts)

    result = f"{words} Rupees"

    if paise > 0:
        result += f" and {two_digits(paise)} Paise"

    return f"{result} Only"


def two_digits(n: int) -> str:
    if n < 20:
        return ONES[n]

    return f"{TENS[n // 10]} {ONES[n % 10]}".strip()


def three_digits(n: int) -> str:
    if n >= 100:
        rem = two_digits(n % 100)
        return f"{ONES[n // 100]} Hundred {rem}".strip()

    return two_digits(n)


def prompt(label: str, default: str = "") -> str:
    """Get invoice information from the user"""

    suffix = f" [{default}]" if default else ""
    val = input(f"{label}{suffix}: ").strip()

    return val if val else default
