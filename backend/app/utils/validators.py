from app.schemas.schemas import StructuredQuery


# ============================================================
# ALLOWED VALUES
# ============================================================

ALLOWED_QUERY_TYPES = {
    "purchase_orders",
    "po_details",
    "receipts",
    "invoices",
    "reconciliation",
    "aggregate",
    "unknown",
}


ALLOWED_AGGREGATES = {
    None,
    "count",
    "sum",
    "average",
    "total",
    "unmatched_receipts",
    "unmatched_invoices",
}


ALLOWED_GROUP_BY = {
    None,
    "po_number",
    "vendor_name",
    "vendor_id",
    "status",
    "material_id",
    "document_type",
}


ALLOWED_SORT_FIELDS = {
    None,
    "po_number",
    "vendor_name",
    "po_date",
    "total_amount",
    "status",
    "received_amount",
    "invoice_amount",
    "quantity_difference",
    "receipt_invoice_difference",
}


# ============================================================
# QUERY VALIDATION
# ============================================================

def validate_structured_query(
    query: StructuredQuery,
) -> tuple[bool, list[str]]:
    """
    Validate an AI-generated structured query.

    The AI is never allowed to generate arbitrary SQL.

    It must produce a query matching our predefined
    structure.
    """

    errors: list[str] = []

    # --------------------------------------------------------
    # Query type
    # --------------------------------------------------------

    if query.query_type not in ALLOWED_QUERY_TYPES:
        errors.append(
            f"Unsupported query type: {query.query_type}"
        )

    # --------------------------------------------------------
    # Aggregate
    # --------------------------------------------------------

    if query.aggregate not in ALLOWED_AGGREGATES:
        errors.append(
            f"Unsupported aggregate: {query.aggregate}"
        )

    # --------------------------------------------------------
    # Group by
    # --------------------------------------------------------

    if query.group_by not in ALLOWED_GROUP_BY:
        errors.append(
            f"Unsupported group_by field: {query.group_by}"
        )

    # --------------------------------------------------------
    # Sort
    # --------------------------------------------------------

    if query.sort_by not in ALLOWED_SORT_FIELDS:
        errors.append(
            f"Unsupported sort field: {query.sort_by}"
        )

    # --------------------------------------------------------
    # Limit
    # --------------------------------------------------------

    if query.limit < 1:
        errors.append(
            "Query limit must be at least 1."
        )

    if query.limit > 100:
        errors.append(
            "Query limit cannot exceed 100."
        )

    # --------------------------------------------------------
    # Confidence
    # --------------------------------------------------------

    if not 0 <= query.confidence <= 1:
        errors.append(
            "Confidence must be between 0 and 1."
        )

    # --------------------------------------------------------
    # Ambiguity
    # --------------------------------------------------------

    if (
        query.ambiguous
        and not query.clarification_question
    ):
        errors.append(
            "An ambiguous query must include "
            "a clarification question."
        )

    # --------------------------------------------------------
    # Date range
    # --------------------------------------------------------

    filters = query.filters

    if (
        filters.date_from is not None
        and filters.date_to is not None
        and filters.date_from > filters.date_to
    ):
        errors.append(
            "date_from cannot be later than date_to."
        )

    # --------------------------------------------------------
    # Amount range
    # --------------------------------------------------------

    if (
        filters.min_amount is not None
        and filters.max_amount is not None
        and filters.min_amount > filters.max_amount
    ):
        errors.append(
            "min_amount cannot be greater than max_amount."
        )

    # --------------------------------------------------------
    # Quantity range
    # --------------------------------------------------------

    if (
        filters.min_quantity is not None
        and filters.max_quantity is not None
        and filters.min_quantity > filters.max_quantity
    ):
        errors.append(
            "min_quantity cannot be greater than max_quantity."
        )

    return len(errors) == 0, errors


# ============================================================
# QUERY SAFETY
# ============================================================

def is_safe_query(
    query: StructuredQuery,
) -> bool:
    """
    Returns True only when the query conforms to
    our predefined safe query structure.
    """

    valid, _ = validate_structured_query(query)

    return valid


# ============================================================
# CONFIDENCE CHECK
# ============================================================

def requires_clarification(
    query: StructuredQuery,
    minimum_confidence: float = 0.70,
) -> bool:
    """
    Determine whether the system should ask the user
    for clarification.

    We don't want the AI guessing when the question
    is ambiguous.
    """

    if query.ambiguous:
        return True

    if query.confidence < minimum_confidence:
        return True

    return False


# ============================================================
# FILTER CHECK
# ============================================================

def has_filters(
    query: StructuredQuery,
) -> bool:
    """
    Determine whether the structured query contains
    any actual filtering criteria.
    """

    filters = query.filters

    values = [
        filters.po_number,
        filters.vendor_name,
        filters.vendor_id,
        filters.material_id,
        filters.material_description,
        filters.status,
        filters.document_type,
        filters.min_amount,
        filters.max_amount,
        filters.min_quantity,
        filters.max_quantity,
        filters.date_from,
        filters.date_to,
    ]

    return any(
        value is not None
        for value in values
    )