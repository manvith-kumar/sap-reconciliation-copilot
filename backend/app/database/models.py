from datetime import date, datetime

from sqlalchemy import (
    Date,
    DateTime,
    Float,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


# ============================================================
# PURCHASE ORDER HEADER
# ============================================================

class POHeader(Base):
    """
    Purchase Order Header.

    One record represents one purchase order.
    """

    __tablename__ = "po_header"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    po_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    company_code: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    vendor_id: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    vendor_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True,
    )

    po_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    currency: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default="INR",
    )

    total_amount: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="OPEN",
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    def __repr__(self) -> str:
        return (
            f"<POHeader("
            f"po_number={self.po_number}, "
            f"vendor={self.vendor_name}, "
            f"amount={self.total_amount}"
            f")>"
        )


# ============================================================
# PURCHASE ORDER LINE
# ============================================================

class POLine(Base):
    """
    Purchase Order Line.

    One PO can contain multiple line items.
    """

    __tablename__ = "po_line"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    po_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    line_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    material_id: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    material_description: Mapped[str] = mapped_column(
        String(250),
        nullable=False,
    )

    ordered_quantity: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    unit_price: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    tax_rate: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
    )

    line_amount: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "po_number",
            "line_number",
            name="uq_po_line",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<POLine("
            f"po_number={self.po_number}, "
            f"line={self.line_number}, "
            f"material={self.material_id}"
            f")>"
        )


# ============================================================
# GOODS RECEIPT / INVOICE RECEIPT
# ============================================================

class ReceiptInvoice(Base):
    """
    Goods Receipt / Invoice Receipt table.

    document_type can be:

        GOODS_RECEIPT
        INVOICE_RECEIPT
    """

    __tablename__ = "receipt_invoice"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    document_id: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    po_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    line_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    document_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        index=True,
    )

    document_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    received_quantity: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
    )

    invoice_quantity: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
    )

    received_amount: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
    )

    invoice_amount: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
    )

    currency: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default="INR",
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="POSTED",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    def __repr__(self) -> str:
        return (
            f"<ReceiptInvoice("
            f"document_id={self.document_id}, "
            f"po_number={self.po_number}, "
            f"type={self.document_type}"
            f")>"
        )