from collections import defaultdict
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import POHeader, POLine, ReceiptInvoice
from app.schemas.schemas import ReconciliationResult
from app.utils.helpers import safe_float


# ============================================================
# RECONCILIATION SERVICE
# ============================================================

class ReconciliationService:
    """
    Handles deterministic SAP purchase order reconciliation.

    IMPORTANT:
    This service does not use an LLM.

    All calculations are performed directly from
    database records.
    """

    # --------------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------------

    def __init__(self, db: Session):
        self.db = db

    # --------------------------------------------------------
    # GET PO LINE
    # --------------------------------------------------------

    def get_po_line(
        self,
        po_number: str,
        line_number: int,
    ) -> POLine | None:
        """
        Retrieve one purchase order line.
        """

        statement = (
            select(POLine)
            .where(
                POLine.po_number == po_number,
                POLine.line_number == line_number,
            )
        )

        return self.db.execute(
            statement
        ).scalar_one_or_none()

    # --------------------------------------------------------
    # GET TRANSACTIONS
    # --------------------------------------------------------

    def get_transactions(
        self,
        po_number: str,
        line_number: int,
    ) -> list[ReceiptInvoice]:
        """
        Retrieve all receipt/invoice transactions
        for a PO line.
        """

        statement = (
            select(ReceiptInvoice)
            .where(
                ReceiptInvoice.po_number == po_number,
                ReceiptInvoice.line_number == line_number,
            )
            .order_by(
                ReceiptInvoice.document_date.asc()
            )
        )

        return list(
            self.db.execute(statement).scalars().all()
        )

    # --------------------------------------------------------
    # CALCULATE LINE RECONCILIATION
    # --------------------------------------------------------

    def reconcile_line(
        self,
        po_line: POLine,
    ) -> ReconciliationResult:
        """
        Reconcile one PO line against its receipts
        and invoices.
        """

        transactions = self.get_transactions(
            po_line.po_number,
            po_line.line_number,
        )

        received_quantity = 0.0
        invoiced_quantity = 0.0

        received_amount = 0.0
        invoiced_amount = 0.0

        # ----------------------------------------------------
        # SUM RECEIPTS AND INVOICES
        # ----------------------------------------------------

        for transaction in transactions:

            if transaction.document_type == "GOODS_RECEIPT":

                received_quantity += safe_float(
                    transaction.received_quantity
                )

                received_amount += safe_float(
                    transaction.received_amount
                )

            elif transaction.document_type == "INVOICE_RECEIPT":

                invoiced_quantity += safe_float(
                    transaction.invoice_quantity
                )

                invoiced_amount += safe_float(
                    transaction.invoice_amount
                )

        # ----------------------------------------------------
        # PO VALUES
        # ----------------------------------------------------

        ordered_quantity = safe_float(
            po_line.ordered_quantity
        )

        ordered_amount = safe_float(
            po_line.line_amount
        )

        # ----------------------------------------------------
        # DIFFERENCES
        # ----------------------------------------------------

        quantity_difference = (
            ordered_quantity
            - received_quantity
        )

        receipt_invoice_difference = (
            received_amount
            - invoiced_amount
        )

        # ----------------------------------------------------
        # STATUS
        # ----------------------------------------------------

        status = self._calculate_status(
            ordered_quantity=ordered_quantity,
            received_quantity=received_quantity,
            invoiced_quantity=invoiced_quantity,
            ordered_amount=ordered_amount,
            received_amount=received_amount,
            invoiced_amount=invoiced_amount,
        )

        # ----------------------------------------------------
        # MATCHED
        # ----------------------------------------------------

        is_matched = (
            abs(quantity_difference) < 0.0001
            and abs(receipt_invoice_difference) < 0.01
        )

        return ReconciliationResult(
            po_number=po_line.po_number,
            line_number=po_line.line_number,

            ordered_quantity=ordered_quantity,
            received_quantity=received_quantity,
            invoiced_quantity=invoiced_quantity,

            ordered_amount=ordered_amount,
            received_amount=received_amount,
            invoiced_amount=invoiced_amount,

            quantity_difference=quantity_difference,

            receipt_invoice_difference=(
                receipt_invoice_difference
            ),

            status=status,

            is_matched=is_matched,
        )

    # --------------------------------------------------------
    # STATUS CALCULATION
    # --------------------------------------------------------

    def _calculate_status(
        self,
        ordered_quantity: float,
        received_quantity: float,
        invoiced_quantity: float,
        ordered_amount: float,
        received_amount: float,
        invoiced_amount: float,
    ) -> str:
        """
        Determine the reconciliation status.
        """

        # No receipt
        if received_quantity == 0:
            return "NOT_RECEIVED"

        # Receipt quantity mismatch
        if abs(
            ordered_quantity - received_quantity
        ) > 0.0001:

            if received_quantity < ordered_quantity:
                return "PARTIALLY_RECEIVED"

            return "RECEIPT_QUANTITY_MISMATCH"

        # Invoice quantity mismatch
        if abs(
            received_quantity - invoiced_quantity
        ) > 0.0001:

            return "INVOICE_QUANTITY_MISMATCH"

        # Receipt and invoice amount mismatch
        if abs(
            received_amount - invoiced_amount
        ) > 0.01:

            return "INVOICE_AMOUNT_MISMATCH"

        # Everything matches
        return "MATCHED"

    # --------------------------------------------------------
    # RECONCILE PO
    # --------------------------------------------------------

    def reconcile_po(
        self,
        po_number: str,
    ) -> list[ReconciliationResult]:
        """
        Reconcile every line of a purchase order.
        """

        statement = (
            select(POLine)
            .where(
                POLine.po_number == po_number
            )
            .order_by(
                POLine.line_number.asc()
            )
        )

        lines = list(
            self.db.execute(statement).scalars().all()
        )

        return [
            self.reconcile_line(line)
            for line in lines
        ]

    # --------------------------------------------------------
    # RECONCILE ALL POs
    # --------------------------------------------------------

    def reconcile_all(
        self,
    ) -> list[ReconciliationResult]:
        """
        Reconcile every PO line in the database.
        """

        statement = (
            select(POLine)
            .order_by(
                POLine.po_number.asc(),
                POLine.line_number.asc(),
            )
        )

        lines = list(
            self.db.execute(statement).scalars().all()
        )

        return [
            self.reconcile_line(line)
            for line in lines
        ]

    # --------------------------------------------------------
    # GET UNMATCHED LINES
    # --------------------------------------------------------

    def get_unmatched_lines(
        self,
    ) -> list[ReconciliationResult]:
        """
        Return all PO lines that are not fully matched.
        """

        results = self.reconcile_all()

        return [
            result
            for result in results
            if not result.is_matched
        ]

    # --------------------------------------------------------
    # GET UNMATCHED RECEIPTS
    # --------------------------------------------------------

    def get_unmatched_receipts(
        self,
        minimum_difference: float = 0.0,
    ) -> list[ReconciliationResult]:
        """
        Return lines where receipt value differs
        from invoice value.

        This is especially useful for questions such as:

        "Which POs have unmatched receipts over ₹1,000?"
        """

        results = self.reconcile_all()

        return [
            result
            for result in results
            if (
                abs(result.receipt_invoice_difference)
                > minimum_difference
            )
        ]

    # --------------------------------------------------------
    # GET UNMATCHED INVOICES
    # --------------------------------------------------------

    def get_unmatched_invoices(
        self,
        minimum_difference: float = 0.0,
    ) -> list[ReconciliationResult]:
        """
        Return lines where invoice value differs
        from receipt value.
        """

        results = self.reconcile_all()

        return [
            result
            for result in results
            if (
                abs(result.receipt_invoice_difference)
                > minimum_difference
            )
        ]

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    def get_summary(self) -> dict[str, Any]:
        """
        Generate reconciliation summary statistics.
        """

        results = self.reconcile_all()

        total_lines = len(results)

        matched = sum(
            1
            for result in results
            if result.is_matched
        )

        unmatched = total_lines - matched

        partially_received = sum(
            1
            for result in results
            if result.status == "PARTIALLY_RECEIVED"
        )

        not_received = sum(
            1
            for result in results
            if result.status == "NOT_RECEIVED"
        )

        quantity_mismatches = sum(
            1
            for result in results
            if "QUANTITY_MISMATCH"
            in result.status
        )

        invoice_mismatches = sum(
            1
            for result in results
            if "INVOICE"
            in result.status
        )

        return {
            "total_lines": total_lines,
            "matched": matched,
            "unmatched": unmatched,
            "partially_received": partially_received,
            "not_received": not_received,
            "quantity_mismatches": quantity_mismatches,
            "invoice_mismatches": invoice_mismatches,
        }


# ============================================================
# CONVENIENCE FUNCTION
# ============================================================

def reconcile_po(
    db: Session,
    po_number: str,
) -> list[ReconciliationResult]:
    """
    Convenience wrapper.
    """

    service = ReconciliationService(db)

    return service.reconcile_po(po_number)