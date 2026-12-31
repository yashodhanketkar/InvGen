from lib.constants import REPLACEMENTS


def escape_latex(text: str) -> str:
    """Handle escape letters and symbols for tex compiler"""

    for char, escaped in REPLACEMENTS.items():
        text = text.replace(char, escaped)

    return text


def format_inr(amount: float) -> str:
    """Format a numeric amount into Indian Rupee Format."""

    whole, dec = f"{amount:.2f}".split(".")

    if len(whole) <= 3:
        return f"{whole}.{dec}"

    last_three = whole[-3:]
    rest = whole[:-3]
    parts = []

    while len(rest) > 2:
        parts.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.append(rest)

    return f"{','.join(reversed(parts))},{last_three}.{dec}"
