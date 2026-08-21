from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field, ConfigDict


# ============================================================
# COMMON
# ============================================================

class APIResponse(BaseModel):
    """
    Standard response structure used by API endpoints.
    """

    success: bool = True
    message: str


# ============================================================
# PURCHASE ORDER SCHEMAS
# ============================================================

class PurchaseOrderResponse(BaseModel):
    """
    Purchase order header returned by the API.
    """

    model_config = ConfigDict(from_attributes=True)

    po_number: str
    company_code: str
    vendor_id: str
    vendor_name: str
    po_date: date
    currency: str
    total_amount: float
    status: str


class PurchaseOrderLineResponse(BaseModel):
    """
    Individual purchase order line.
    """

    model_config = ConfigDict(from_attributes=True)

    po_number: str
    line_number: int
    material_id: str
    material_description: str
    ordered_quantity: float
    unit_price: float
    tax_rate: float
    line_amount: float


# ============================================================
# RECEIPT / INVOICE SCHEMAS
# ============================================================

class ReceiptInvoiceResponse(BaseModel):
    """
    Goods receipt or invoice receipt returned by the API.
    """

    model_config = ConfigDict(from_attributes=True)

    document_id: str
    po_number: str
    line_number: int
    document_type: str
    document_date: date

    received_quantity: float
    invoice_quantity: float

    received_amount: float
    invoice_amount: float

    currency: str
    status: str


# ============================================================
# CHAT REQUEST
# ============================================================

class ChatRequest(BaseModel):
    """
    User's natural-language question.
    """

    question: str = Field(
        ...,
        min_length=2,
        max_length=1000,
        description="Natural-language question about SAP purchase order data.",
    )


# ============================================================
# QUERY TYPE
# ============================================================

QueryType = Literal[
    "purchase_orders",
    "po_details",
    "receipts",
    "invoices",
    "reconciliation",
    "aggregate",
    "unknown",
]


# ============================================================
# QUERY FILTERS
# ============================================================

class QueryFilters(BaseModel):
    """
    Structured filters extracted from a user's question.
    """

    po_number: str | None = None
    vendor_name: str | None = None
    vendor_id: str | None = None

    material_id: str | None = None
    material_description: str | None = None

    status: str | None = None
    document_type: str | None = None

    min_amount: float | None = None
    max_amount: float | None = None

    min_quantity: float | None = None
    max_quantity: float | None = None

    date_from: date | None = None
    date_to: date | None = None


# ============================================================
# STRUCTURED QUERY
# ============================================================

class StructuredQuery(BaseModel):
    """
    Represents the safe structured interpretation of
    a natural-language question.

    The AI/query parser will produce this structure.

    IMPORTANT:
    The AI does NOT generate arbitrary SQL.

    It only selects from our predefined query types
    and filters.
    """

    query_type: QueryType = "unknown"

    filters: QueryFilters = Field(
        default_factory=QueryFilters
    )

    aggregate: str | None = None

    group_by: str | None = None

    sort_by: str | None = None

    sort_order: Literal[
        "asc",
        "desc",
    ] = "asc"

    limit: int = Field(
        default=50,
        ge=1,
        le=100,
    )

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )

    ambiguous: bool = False

    clarification_question: str | None = None


# ============================================================
# QUERY RESULT
# ============================================================

class QueryResult(BaseModel):
    """
    Result returned by the deterministic query engine.
    """

    columns: list[str] = Field(
        default_factory=list
    )

    rows: list[dict[str, Any]] = Field(
        default_factory=list
    )

    row_count: int = 0

    query_type: QueryType = "unknown"

    filters_applied: dict[str, Any] = Field(
        default_factory=dict
    )


# ============================================================
# GROUNDING SOURCE
# ============================================================

class GroundingSource(BaseModel):
    """
    Identifies exactly where an answer came from.
    """

    source_type: str

    table: str

    record_id: str | None = None

    po_number: str | None = None

    description: str | None = None


# ============================================================
# CHAT RESPONSE
# ============================================================

class ChatResponse(BaseModel):
    """
    Complete response returned to the frontend.
    """

    success: bool = True

    question: str

    answer: str

    query_type: QueryType

    structured_query: StructuredQuery | None = None

    result: QueryResult | None = None

    sources: list[GroundingSource] = Field(
        default_factory=list
    )

    grounded: bool = False

    needs_clarification: bool = False

    clarification_question: str | None = None


# ============================================================
# RECONCILIATION RESULT
# ============================================================

class ReconciliationResult(BaseModel):
    """
    Reconciliation information for a PO line.
    """

    po_number: str

    line_number: int

    ordered_quantity: float

    received_quantity: float

    invoiced_quantity: float

    ordered_amount: float

    received_amount: float

    invoiced_amount: float

    quantity_difference: float

    receipt_invoice_difference: float

    status: str

    is_matched: bool


# ============================================================
# DASHBOARD STATISTICS
# ============================================================

class DashboardStats(BaseModel):
    """
    High-level statistics shown on the dashboard.
    """

    total_purchase_orders: int

    total_po_value: float

    fully_received: int

    partially_received: int

    not_received: int

    quantity_mismatches: int

    invoice_mismatches: int

    matched_lines: int

    unmatched_lines: int

    total_receipt_value: float

    total_invoice_value: float


# ============================================================
# PAGINATION
# ============================================================

class Pagination(BaseModel):
    """
    Pagination metadata.
    """

    page: int = Field(
        default=1,
        ge=1,
    )

    page_size: int = Field(
        default=50,
        ge=1,
        le=100,
    )

    total: int = 0

    total_pages: int = 0