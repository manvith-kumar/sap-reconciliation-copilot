import re

from app.schemas.schemas import (
    QueryFilters,
    StructuredQuery,
)

from app.utils.validators import (
    validate_structured_query,
)


class QueryParser:
    """
    Converts natural-language questions into StructuredQuery objects.

    Deterministic patterns are checked first.
    If no deterministic pattern matches, the optional LLM
    service is used as a fallback.
    """

    def __init__(self, llm_service=None):
        self.llm_service = llm_service

    # ========================================================
    # MAIN PARSE FUNCTION
    # ========================================================

    def parse(self, question: str) -> StructuredQuery:

        question = question.strip()

        if not question:
            return StructuredQuery(
                query_type="unknown",
                ambiguous=True,
                clarification_question=(
                    "Please enter a question about purchase orders, "
                    "receipts, invoices, or reconciliation."
                ),
            )

        # ----------------------------------------------------
        # DETERMINISTIC PARSER
        # ----------------------------------------------------

        query = self._parse_deterministic(question)

        if query is not None:
            return query

        # ----------------------------------------------------
        # LLM FALLBACK
        # ----------------------------------------------------

        if self.llm_service is not None:

            try:

                query = self.llm_service.parse_question(question)

                valid, errors = validate_structured_query(query)

                if valid:
                    return query

            except Exception as exc:
                print(
                    f"[QueryParser] LLM fallback failed: {exc}"
                )

        # ----------------------------------------------------
        # UNKNOWN QUERY
        # ----------------------------------------------------

        return StructuredQuery(
            query_type="unknown",
            confidence=0.0,
            ambiguous=True,
            clarification_question=(
                "Could you clarify whether you want purchase orders, "
                "PO details, receipts, invoices, or reconciliation "
                "information?"
            ),
        )

    # ========================================================
    # DETERMINISTIC PARSER
    # ========================================================

    def _parse_deterministic(
        self,
        question: str,
    ) -> StructuredQuery | None:

        text = question.lower().strip()

        # ----------------------------------------------------
        # PO NUMBER
        # ----------------------------------------------------

        po_match = re.search(
            r"\bpo[\s-]?(\d{4,})\b",
            text,
            re.IGNORECASE,
        )

        po_number = None

        if po_match:
            po_number = "PO" + po_match.group(1)

        # ----------------------------------------------------
        # UNMATCHED RECEIPTS
        # ----------------------------------------------------

        if (
            "unmatched receipt" in text
            or "unmatched receipts" in text
            or "receipt mismatch" in text
            or "receipt mismatches" in text
        ):

            min_amount = self._extract_amount(question)

            return StructuredQuery(
                query_type="aggregate",
                aggregate="unmatched_receipts",
                group_by="po_number",
                filters=QueryFilters(
                    po_number=po_number,
                    min_amount=min_amount,
                ),
                confidence=0.98,
            )

        # ----------------------------------------------------
        # INVOICE AMOUNT MISMATCH
        # ----------------------------------------------------
        #
        # IMPORTANT:
        # This must appear BEFORE the generic "invoice"
        # condition below.
        #

        if (
            "invoice mismatch" in text
            or "invoice mismatches" in text
            or "invoice amount mismatch" in text
            or "invoice amount mismatches" in text
            or "invoice discrepancy" in text
            or "invoice discrepancies" in text
            or "invoices do not match" in text
            or "invoice does not match" in text
        ):

            return StructuredQuery(
                query_type="reconciliation",
                filters=QueryFilters(
                    po_number=po_number,
                    status="INVOICE_AMOUNT_MISMATCH",
                ),
                confidence=0.98,
            )

        # ----------------------------------------------------
        # PARTIALLY RECEIVED
        # ----------------------------------------------------

        if (
            "partially received" in text
            or "partial receipt" in text
        ):

            return StructuredQuery(
                query_type="reconciliation",
                filters=QueryFilters(
                    po_number=po_number,
                    status="PARTIALLY_RECEIVED",
                ),
                confidence=0.98,
            )

        # ----------------------------------------------------
        # FULLY RECEIVED
        # ----------------------------------------------------

        if (
            "fully received" in text
            or "fully-received" in text
        ):

            return StructuredQuery(
                query_type="reconciliation",
                filters=QueryFilters(
                    po_number=po_number,
                    status="FULLY_RECEIVED",
                ),
                confidence=0.98,
            )

        # ----------------------------------------------------
        # NOT RECEIVED
        # ----------------------------------------------------

        if (
            "not received" in text
            or "not-received" in text
            or "no receipt" in text
            or "no receipts" in text
        ):

            return StructuredQuery(
                query_type="reconciliation",
                filters=QueryFilters(
                    po_number=po_number,
                    status="NOT_RECEIVED",
                ),
                confidence=0.98,
            )

        # ----------------------------------------------------
        # RECEIPT QUANTITY MISMATCH
        # ----------------------------------------------------

        if (
            "receipt quantity mismatch" in text
            or "receipt quantity mismatches" in text
            or "receipt quantity discrepancy" in text
            or "receipt quantity discrepancies" in text
        ):

            return StructuredQuery(
                query_type="reconciliation",
                filters=QueryFilters(
                    po_number=po_number,
                    status="RECEIPT_QUANTITY_MISMATCH",
                ),
                confidence=0.98,
            )

        # ----------------------------------------------------
        # RECEIPTS
        # ----------------------------------------------------

        if (
            "receipt" in text
            or "receipts" in text
            or "goods receipt" in text
        ):

            return StructuredQuery(
                query_type="receipts",
                filters=QueryFilters(
                    po_number=po_number
                ),
                confidence=0.95,
            )

        # ----------------------------------------------------
        # INVOICES
        # ----------------------------------------------------

        if (
            "invoice" in text
            or "invoices" in text
        ):

            return StructuredQuery(
                query_type="invoices",
                filters=QueryFilters(
                    po_number=po_number
                ),
                confidence=0.95,
            )

        # ----------------------------------------------------
        # COUNT PURCHASE ORDERS
        # ----------------------------------------------------

        if (
            "how many purchase orders" in text
            or "how many pos" in text
            or "number of purchase orders" in text
            or "count of purchase orders" in text
        ):

            return StructuredQuery(
                query_type="aggregate",
                aggregate="count",
                confidence=0.98,
            )

        # ----------------------------------------------------
        # TOTAL PURCHASE ORDER VALUE
        # ----------------------------------------------------

        if (
            "total purchase order value" in text
            or "total po value" in text
            or "total po amount" in text
            or "sum of purchase orders" in text
        ):

            return StructuredQuery(
                query_type="aggregate",
                aggregate="total",
                confidence=0.98,
            )

        # ----------------------------------------------------
        # SPECIFIC PO
        # ----------------------------------------------------

        if po_number:

            return StructuredQuery(
                query_type="purchase_orders",
                filters=QueryFilters(
                    po_number=po_number
                ),
                confidence=0.99,
            )

        # ----------------------------------------------------
        # ALL PURCHASE ORDERS
        # ----------------------------------------------------

        if (
            "all purchase orders" in text
            or "all pos" in text
            or "list purchase orders" in text
            or "show purchase orders" in text
            or "show all pos" in text
        ):

            return StructuredQuery(
                query_type="purchase_orders",
                confidence=0.98,
            )

        return None

    # ========================================================
    # AMOUNT EXTRACTION
    # ========================================================

    def _extract_amount(
        self,
        question: str,
    ) -> float | None:

        match = re.search(
            r"(?:₹|\$|€|£)?\s*"
            r"(\d+(?:,\d{3})*(?:\.\d+)?)",
            question,
        )

        if not match:
            return None

        value = match.group(1)

        value = value.replace(",", "")

        try:
            return float(value)

        except ValueError:
            return None