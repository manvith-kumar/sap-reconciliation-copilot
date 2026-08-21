from app.ai.query_parser import QueryParser
from app.ai.llm_service import LLMService
from app.database.database import SessionLocal
from app.services.query_service import QueryService
from app.utils.helpers import format_currency


class ChatService:
    """
    Main service responsible for handling a user's
    natural-language question.

    Flow:

        Question
            ↓
        QueryParser
            ↓
        StructuredQuery
            ↓
        QueryService
            ↓
        Database
            ↓
        Grounded response
    """

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(self, db=None):

        self.db = db

        # Use local Ollama model when available.
        self.llm_service = LLMService()

        # Give the parser access to the LLM.
        self.query_parser = QueryParser(
            llm_service=self.llm_service
        )

    # ========================================================
    # MAIN CHAT FUNCTION
    # ========================================================

    def ask(self, question: str):

        question = question.strip()

        if not question:

            return {
                "success": False,
                "answer": "Please enter a question.",
                "query": None,
                "rows": [],
                "row_count": 0,
            }

        # ----------------------------------------------------
        # Create database session if one wasn't provided
        # ----------------------------------------------------

        own_session = False

        if self.db is None:

            self.db = SessionLocal()

            own_session = True

        try:

            # ------------------------------------------------
            # STEP 1: Convert question into structured query
            # ------------------------------------------------

            structured_query = self.query_parser.parse(
                question
            )

            # ------------------------------------------------
            # STEP 2: Handle ambiguous questions
            # ------------------------------------------------

            if structured_query.ambiguous:

                return {
                    "success": False,
                    "answer": (
                        structured_query.clarification_question
                        or "Could you please clarify your question?"
                    ),
                    "query": structured_query.model_dump(),
                    "rows": [],
                    "row_count": 0,
                }

            # ------------------------------------------------
            # STEP 3: Execute query against database
            # ------------------------------------------------

            query_service = QueryService(
                self.db
            )

            result = query_service.execute(
                structured_query
            )

            # ------------------------------------------------
            # STEP 4: Generate grounded answer
            # ------------------------------------------------

            answer = self._build_answer(
                question=question,
                query=structured_query,
                rows=result.rows,
            )

            return {
                "success": True,
                "answer": answer,
                "query": structured_query.model_dump(),
                "rows": result.rows,
                "row_count": result.row_count,
            }

        except Exception as exc:

            return {
                "success": False,
                "answer": (
                    "I could not process the question "
                    "because an internal error occurred."
                ),
                "error": str(exc),
                "query": None,
                "rows": [],
                "row_count": 0,
            }

        finally:

            if own_session:

                self.db.close()

    # ========================================================
    # GROUNDED ANSWER GENERATOR
    # ========================================================

    def _build_answer(
        self,
        question,
        query,
        rows,
    ):

        if not rows:

            return (
                "I couldn't find any matching records "
                "in the SAP mock data."
            )

        # ----------------------------------------------------
        # PURCHASE ORDERS
        # ----------------------------------------------------

        if query.query_type == "purchase_orders":

            return self._purchase_order_answer(
                rows
            )

        # ----------------------------------------------------
        # RECONCILIATION
        # ----------------------------------------------------

        if query.query_type == "reconciliation":

            return self._reconciliation_answer(
                rows
            )

        # ----------------------------------------------------
        # UNMATCHED RECEIPTS
        # ----------------------------------------------------

        if (
            query.query_type == "aggregate"
            and query.aggregate == "unmatched_receipts"
        ):

            return self._unmatched_receipts_answer(
                rows
            )

        # ----------------------------------------------------
        # RECEIPTS
        # ----------------------------------------------------

        if query.query_type == "receipts":

            return self._generic_table_answer(
                rows,
                "receipt"
            )

        # ----------------------------------------------------
        # INVOICES
        # ----------------------------------------------------

        if query.query_type == "invoices":

            return self._generic_table_answer(
                rows,
                "invoice"
            )

        # ----------------------------------------------------
        # AGGREGATE
        # ----------------------------------------------------

        if query.query_type == "aggregate":

            return self._aggregate_answer(
                query,
                rows
            )

        # ----------------------------------------------------
        # FALLBACK
        # ----------------------------------------------------

        return (
            f"I found {len(rows)} matching record(s) "
            "in the SAP data."
        )

    # ========================================================
    # PURCHASE ORDER ANSWER
    # ========================================================

    def _purchase_order_answer(
        self,
        rows,
    ):

        if len(rows) == 1:

            row = rows[0]

            return (
                f"PO {row.get('po_number')} belongs to "
                f"{row.get('vendor_name')}. "
                f"The PO amount is "
                f"{format_currency(row.get('total_amount', 0))}. "
                f"It was created on {row.get('po_date')} "
                f"and currently has status "
                f"{row.get('status')}."
            )

        answer = (
            f"I found {len(rows)} purchase orders:\n"
        )

        for row in rows:

            answer += (
                f"- {row.get('po_number')}: "
                f"{row.get('vendor_name')} — "
                f"{format_currency(row.get('total_amount', 0))} "
                f"— {row.get('status')}\n"
            )

        return answer.strip()

    # ========================================================
    # RECONCILIATION ANSWER
    # ========================================================

    def _reconciliation_answer(
        self,
        rows,
    ):

        answer = (
            f"I found {len(rows)} reconciliation record(s):\n"
        )

        for row in rows:

            po = row.get(
                "po_number",
                "Unknown"
            )

            status = row.get(
                "status",
                "Unknown"
            )

            quantity_difference = row.get(
                "quantity_difference",
                0
            )

            amount_difference = row.get(
                "receipt_invoice_difference",
                0
            )

            answer += (
                f"- {po}: {status}. "
                f"Quantity difference: "
                f"{quantity_difference}. "
                f"Receipt/invoice difference: "
                f"{format_currency(amount_difference)}.\n"
            )

        return answer.strip()

    # ========================================================
    # UNMATCHED RECEIPTS ANSWER
    # ========================================================

    def _unmatched_receipts_answer(
        self,
        rows,
    ):

        answer = (
            f"I found {len(rows)} PO(s) with unmatched "
            "receipt/invoice amounts:\n"
        )

        for row in rows:

            po = row.get(
                "po_number",
                "Unknown"
            )

            difference = row.get(
                "receipt_invoice_difference",
                0
            )

            status = row.get(
                "status",
                "Unknown"
            )

            answer += (
                f"- {po}: difference "
                f"{format_currency(difference)} "
                f"({status}).\n"
            )

        return answer.strip()

    # ========================================================
    # GENERIC TABLE ANSWER
    # ========================================================

    def _generic_table_answer(
        self,
        rows,
        record_type,
    ):

        return (
            f"I found {len(rows)} matching "
            f"{record_type} record(s) in the SAP data."
        )

    # ========================================================
    # AGGREGATE ANSWER
    # ========================================================

    def _aggregate_answer(
        self,
        query,
        rows,
    ):

        # ----------------------------------------------------
        # COUNT
        # ----------------------------------------------------

        if query.aggregate == "count":

            if rows and isinstance(rows[0], dict):

                count = (
                    rows[0].get("count")
                    or rows[0].get("COUNT")
                    or rows[0].get("total")
                    or rows[0].get("count(*)")
                )

                if count is not None:

                    return (
                        f"There are {int(count)} purchase orders "
                        "in the SAP database."
                    )

            return (
                f"The database contains "
                f"{len(rows)} matching record(s)."
            )

        # ----------------------------------------------------
        # TOTAL
        # ----------------------------------------------------

        if query.aggregate == "total":

            total = 0

            for row in rows:

                value = row.get(
                    "total_amount",
                    0
                )

                if value is not None:

                    total += float(value)

            return (
                f"The total purchase order value "
                f"is {format_currency(total)}."
            )

        # ----------------------------------------------------
        # FALLBACK
        # ----------------------------------------------------

        return (
            f"I found {len(rows)} matching "
            "record(s) in the SAP data."
        )