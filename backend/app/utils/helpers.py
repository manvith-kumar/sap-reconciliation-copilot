from datetime import date, datetime
from decimal import Decimal
from typing import Any


# ============================================================
# TEXT HELPERS
# ============================================================

def clean_question(question: str) -> str:
    """
    Clean a user's natural-language question.

    We do not change the meaning of the question.
    We only remove unnecessary whitespace.
    """

    if not question:
        return ""

    return " ".join(question.strip().split())


# ============================================================
# CURRENCY HELPERS
# ============================================================

def format_currency(
    amount: float | int | Decimal | None,
    currency: str = "INR",
) -> str:
    """
    Format a number as a readable currency value.
    """

    if amount is None:
        amount = 0

    try:
        value = float(amount)
    except (TypeError, ValueError):
        value = 0.0

    symbols = {
        "INR": "₹",
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
    }

    symbol = symbols.get(
        currency.upper(),
        currency.upper() + " ",
    )

    return f"{symbol}{value:,.2f}"


# ============================================================
# NUMBER HELPERS
# ============================================================

def format_number(
    value: float | int | Decimal | None,
    decimals: int = 2,
) -> str:
    """
    Format numeric values for display.
    """

    if value is None:
        value = 0

    try:
        number = float(value)
    except (TypeError, ValueError):
        number = 0.0

    return f"{number:,.{decimals}f}"


# ============================================================
# DATE HELPERS
# ============================================================

def format_date(
    value: date | datetime | str | None,
) -> str:
    """
    Convert a date into YYYY-MM-DD format.
    """

    if value is None:
        return ""

    if isinstance(value, datetime):
        return value.date().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    return str(value)


# ============================================================
# DATABASE ROW HELPERS
# ============================================================

def row_to_dict(row: Any) -> dict[str, Any]:
    """
    Convert a SQLAlchemy row/model into a dictionary.

    Handles common SQLAlchemy model objects.
    """

    if row is None:
        return {}

    # SQLAlchemy model
    if hasattr(row, "__table__"):
        result = {}

        for column in row.__table__.columns:
            value = getattr(row, column.name)

            if isinstance(value, (date, datetime)):
                value = value.isoformat()

            result[column.name] = value

        return result

    # SQLAlchemy Row
    if hasattr(row, "_mapping"):
        return dict(row._mapping)

    # Normal dictionary
    if isinstance(row, dict):
        return dict(row)

    return {
        "value": row
    }


def rows_to_dicts(rows: list[Any]) -> list[dict[str, Any]]:
    """
    Convert multiple database rows to dictionaries.
    """

    return [
        row_to_dict(row)
        for row in rows
    ]


# ============================================================
# VALUE HELPERS
# ============================================================

def safe_float(
    value: Any,
    default: float = 0.0,
) -> float:
    """
    Safely convert a value into float.
    """

    if value is None:
        return default

    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def safe_int(
    value: Any,
    default: int = 0,
) -> int:
    """
    Safely convert a value into integer.
    """

    if value is None:
        return default

    try:
        return int(value)
    except (TypeError, ValueError):
        return default


# ============================================================
# BOOLEAN HELPERS
# ============================================================

def is_truthy(value: Any) -> bool:
    """
    Convert common values into a boolean.
    """

    if isinstance(value, bool):
        return value

    if value is None:
        return False

    if isinstance(value, str):
        return value.strip().lower() in {
            "true",
            "yes",
            "y",
            "1",
            "matched",
            "match",
        }

    return bool(value)


# ============================================================
# TRUNCATION
# ============================================================

def truncate_text(
    text: str,
    max_length: int = 500,
) -> str:
    """
    Prevent extremely long text from being returned
    to the frontend.
    """

    if not text:
        return ""

    if len(text) <= max_length:
        return text

    return text[: max_length - 3] + "..."


# ============================================================
# LIST HELPERS
# ============================================================

def unique_preserve_order(
    values: list[Any],
) -> list[Any]:
    """
    Remove duplicates while keeping original order.
    """

    seen = set()
    result = []

    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)

    return result