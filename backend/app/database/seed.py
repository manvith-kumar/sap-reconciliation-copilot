from datetime import date, timedelta

from sqlalchemy import delete

from app.database.database import SessionLocal, init_database
from app.database.models import POHeader, POLine, ReceiptInvoice


# ============================================================
# MOCK VENDORS
# ============================================================

VENDORS = [
    {
        "vendor_id": "V001",
        "vendor_name": "ABC Supplies",
        "company_code": "C001",
    },
    {
        "vendor_id": "V002",
        "vendor_name": "XYZ Industries",
        "company_code": "C001",
    },
    {
        "vendor_id": "V003",
        "vendor_name": "PQR Technologies",
        "company_code": "C002",
    },
    {
        "vendor_id": "V004",
        "vendor_name": "Global Components",
        "company_code": "C002",
    },
    {
        "vendor_id": "V005",
        "vendor_name": "Metro Office Solutions",
        "company_code": "C001",
    },
]


# ============================================================
# MATERIALS
# ============================================================

MATERIALS = [
    {
        "material_id": "MAT001",
        "description": "Laptop",
        "unit_price": 50000,
    },
    {
        "material_id": "MAT002",
        "description": "Monitor",
        "unit_price": 18000,
    },
    {
        "material_id": "MAT003",
        "description": "Keyboard",
        "unit_price": 2500,
    },
    {
        "material_id": "MAT004",
        "description": "Mouse",
        "unit_price": 1200,
    },
    {
        "material_id": "MAT005",
        "description": "Office Chair",
        "unit_price": 8500,
    },
]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def create_po_number(number: int) -> str:
    return f"PO{number:04d}"


def add_po(
    db,
    po_number,
    vendor,
    po_date,
    lines,
    status,
):
    """
    Create a purchase order header and its lines.
    """

    total_amount = sum(
        line["line_amount"]
        for line in lines
    )

    header = POHeader(
        po_number=po_number,
        company_code=vendor["company_code"],
        vendor_id=vendor["vendor_id"],
        vendor_name=vendor["vendor_name"],
        po_date=po_date,
        currency="INR",
        total_amount=total_amount,
        status=status,
    )

    db.add(header)

    for line in lines:
        db.add(
            POLine(
                po_number=po_number,
                line_number=line["line_number"],
                material_id=line["material_id"],
                material_description=line["description"],
                ordered_quantity=line["quantity"],
                unit_price=line["unit_price"],
                tax_rate=18.0,
                line_amount=line["line_amount"],
            )
        )


def add_receipt(
    db,
    document_id,
    po_number,
    line_number,
    document_date,
    quantity,
    amount,
):
    db.add(
        ReceiptInvoice(
            document_id=document_id,
            po_number=po_number,
            line_number=line_number,
            document_type="GOODS_RECEIPT",
            document_date=document_date,
            received_quantity=quantity,
            invoice_quantity=0,
            received_amount=amount,
            invoice_amount=0,
            currency="INR",
            status="POSTED",
        )
    )


def add_invoice(
    db,
    document_id,
    po_number,
    line_number,
    document_date,
    quantity,
    amount,
):
    db.add(
        ReceiptInvoice(
            document_id=document_id,
            po_number=po_number,
            line_number=line_number,
            document_type="INVOICE_RECEIPT",
            document_date=document_date,
            received_quantity=0,
            invoice_quantity=quantity,
            received_amount=0,
            invoice_amount=amount,
            currency="INR",
            status="POSTED",
        )
    )


# ============================================================
# SEED DATABASE
# ============================================================

def seed_database():
    """
    Completely rebuilds the mock SAP dataset.
    """

    init_database()

    db = SessionLocal()

    try:
        # ----------------------------------------------------
        # CLEAR OLD DATA
        # ----------------------------------------------------

        db.execute(delete(ReceiptInvoice))
        db.execute(delete(POLine))
        db.execute(delete(POHeader))

        db.commit()

        # ----------------------------------------------------
        # BASE DATE
        # ----------------------------------------------------

        base_date = date(2026, 8, 1)

        # ----------------------------------------------------
        # PO1001
        # FULLY RECEIVED
        # ----------------------------------------------------

        vendor = VENDORS[0]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT001",
                "description": "Laptop",
                "quantity": 2,
                "unit_price": 50000,
                "line_amount": 100000,
            },
            {
                "line_number": 20,
                "material_id": "MAT003",
                "description": "Keyboard",
                "quantity": 2,
                "unit_price": 2500,
                "line_amount": 5000,
            },
        ]

        add_po(
            db,
            "PO1001",
            vendor,
            base_date,
            lines,
            "FULLY_RECEIVED",
        )

        add_receipt(
            db,
            "GR1001",
            "PO1001",
            10,
            base_date + timedelta(days=3),
            2,
            100000,
        )

        add_receipt(
            db,
            "GR1002",
            "PO1001",
            20,
            base_date + timedelta(days=3),
            2,
            5000,
        )

        add_invoice(
            db,
            "IR1001",
            "PO1001",
            10,
            base_date + timedelta(days=4),
            2,
            100000,
        )

        add_invoice(
            db,
            "IR1002",
            "PO1001",
            20,
            base_date + timedelta(days=4),
            2,
            5000,
        )

        # ----------------------------------------------------
        # PO1002
        # PARTIALLY RECEIVED
        # ----------------------------------------------------

        vendor = VENDORS[1]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT001",
                "description": "Laptop",
                "quantity": 4,
                "unit_price": 50000,
                "line_amount": 200000,
            },
        ]

        add_po(
            db,
            "PO1002",
            vendor,
            base_date + timedelta(days=1),
            lines,
            "PARTIALLY_RECEIVED",
        )

        add_receipt(
            db,
            "GR1003",
            "PO1002",
            10,
            base_date + timedelta(days=5),
            2,
            100000,
        )

        add_invoice(
            db,
            "IR1003",
            "PO1002",
            10,
            base_date + timedelta(days=6),
            2,
            100000,
        )

        # ----------------------------------------------------
        # PO1003
        # NOT RECEIVED
        # ----------------------------------------------------

        vendor = VENDORS[2]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT002",
                "description": "Monitor",
                "quantity": 5,
                "unit_price": 18000,
                "line_amount": 90000,
            },
        ]

        add_po(
            db,
            "PO1003",
            vendor,
            base_date + timedelta(days=2),
            lines,
            "NOT_RECEIVED",
        )

        # ----------------------------------------------------
        # PO1004
        # QUANTITY MISMATCH
        # ----------------------------------------------------

        vendor = VENDORS[3]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT003",
                "description": "Keyboard",
                "quantity": 10,
                "unit_price": 2500,
                "line_amount": 25000,
            },
        ]

        add_po(
            db,
            "PO1004",
            vendor,
            base_date + timedelta(days=3),
            lines,
            "RECEIPT_MISMATCH",
        )

        add_receipt(
            db,
            "GR1004",
            "PO1004",
            10,
            base_date + timedelta(days=7),
            12,
            30000,
        )

        add_invoice(
            db,
            "IR1004",
            "PO1004",
            10,
            base_date + timedelta(days=8),
            12,
            30000,
        )

        # ----------------------------------------------------
        # PO1005
        # INVOICE MISMATCH
        # ----------------------------------------------------

        vendor = VENDORS[4]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT005",
                "description": "Office Chair",
                "quantity": 5,
                "unit_price": 8500,
                "line_amount": 42500,
            },
        ]

        add_po(
            db,
            "PO1005",
            vendor,
            base_date + timedelta(days=4),
            lines,
            "INVOICE_MISMATCH",
        )

        add_receipt(
            db,
            "GR1005",
            "PO1005",
            10,
            base_date + timedelta(days=9),
            5,
            42500,
        )

        # Invoice intentionally differs from PO
        add_invoice(
            db,
            "IR1005",
            "PO1005",
            10,
            base_date + timedelta(days=10),
            5,
            47500,
        )

        # ----------------------------------------------------
        # PO1006
        # MULTIPLE RECEIPTS
        # ----------------------------------------------------

        vendor = VENDORS[0]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT002",
                "description": "Monitor",
                "quantity": 10,
                "unit_price": 18000,
                "line_amount": 180000,
            },
        ]

        add_po(
            db,
            "PO1006",
            vendor,
            base_date + timedelta(days=5),
            lines,
            "PARTIALLY_RECEIVED",
        )

        add_receipt(
            db,
            "GR1006",
            "PO1006",
            10,
            base_date + timedelta(days=8),
            3,
            54000,
        )

        add_receipt(
            db,
            "GR1007",
            "PO1006",
            10,
            base_date + timedelta(days=11),
            2,
            36000,
        )

        add_invoice(
            db,
            "IR1006",
            "PO1006",
            10,
            base_date + timedelta(days=12),
            5,
            90000,
        )

        # ----------------------------------------------------
        # PO1007
        # LARGE UNMATCHED RECEIPT
        # ----------------------------------------------------

        vendor = VENDORS[1]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT001",
                "description": "Laptop",
                "quantity": 5,
                "unit_price": 50000,
                "line_amount": 250000,
            },
        ]

        add_po(
            db,
            "PO1007",
            vendor,
            base_date + timedelta(days=6),
            lines,
            "PARTIALLY_RECEIVED",
        )

        # Receipt is 150,000 but invoice is only 100,000
        add_receipt(
            db,
            "GR1008",
            "PO1007",
            10,
            base_date + timedelta(days=10),
            3,
            150000,
        )

        add_invoice(
            db,
            "IR1007",
            "PO1007",
            10,
            base_date + timedelta(days=11),
            2,
            100000,
        )

        # ----------------------------------------------------
        # PO1008
        # MULTI-LINE PO
        # ----------------------------------------------------

        vendor = VENDORS[2]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT002",
                "description": "Monitor",
                "quantity": 3,
                "unit_price": 18000,
                "line_amount": 54000,
            },
            {
                "line_number": 20,
                "material_id": "MAT004",
                "description": "Mouse",
                "quantity": 3,
                "unit_price": 1200,
                "line_amount": 3600,
            },
        ]

        add_po(
            db,
            "PO1008",
            vendor,
            base_date + timedelta(days=7),
            lines,
            "FULLY_RECEIVED",
        )

        add_receipt(
            db,
            "GR1009",
            "PO1008",
            10,
            base_date + timedelta(days=12),
            3,
            54000,
        )

        add_receipt(
            db,
            "GR1010",
            "PO1008",
            20,
            base_date + timedelta(days=12),
            3,
            3600,
        )

        add_invoice(
            db,
            "IR1008",
            "PO1008",
            10,
            base_date + timedelta(days=13),
            3,
            54000,
        )

        add_invoice(
            db,
            "IR1009",
            "PO1008",
            20,
            base_date + timedelta(days=13),
            3,
            3600,
        )

        # ----------------------------------------------------
        # PO1009
        # SMALL OUTSTANDING AMOUNT
        # ----------------------------------------------------

        vendor = VENDORS[3]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT004",
                "description": "Mouse",
                "quantity": 20,
                "unit_price": 1200,
                "line_amount": 24000,
            },
        ]

        add_po(
            db,
            "PO1009",
            vendor,
            base_date + timedelta(days=8),
            lines,
            "PARTIALLY_RECEIVED",
        )

        add_receipt(
            db,
            "GR1011",
            "PO1009",
            10,
            base_date + timedelta(days=13),
            18,
            21600,
        )

        add_invoice(
            db,
            "IR1010",
            "PO1009",
            10,
            base_date + timedelta(days=14),
            18,
            21600,
        )

        # ----------------------------------------------------
        # PO1010
        # FULLY RECEIVED MULTI-LINE
        # ----------------------------------------------------

        vendor = VENDORS[4]

        lines = [
            {
                "line_number": 10,
                "material_id": "MAT005",
                "description": "Office Chair",
                "quantity": 10,
                "unit_price": 8500,
                "line_amount": 85000,
            },
            {
                "line_number": 20,
                "material_id": "MAT004",
                "description": "Mouse",
                "quantity": 10,
                "unit_price": 1200,
                "line_amount": 12000,
            },
        ]

        add_po(
            db,
            "PO1010",
            vendor,
            base_date + timedelta(days=9),
            lines,
            "FULLY_RECEIVED",
        )

        add_receipt(
            db,
            "GR1012",
            "PO1010",
            10,
            base_date + timedelta(days=14),
            10,
            85000,
        )

        add_receipt(
            db,
            "GR1013",
            "PO1010",
            20,
            base_date + timedelta(days=14),
            10,
            12000,
        )

        add_invoice(
            db,
            "IR1011",
            "PO1010",
            10,
            base_date + timedelta(days=15),
            10,
            85000,
        )

        add_invoice(
            db,
            "IR1012",
            "PO1010",
            20,
            base_date + timedelta(days=15),
            10,
            12000,
        )

        # ----------------------------------------------------
        # COMMIT
        # ----------------------------------------------------

        db.commit()

        print("=" * 60)
        print("SAP MOCK DATABASE SEEDED SUCCESSFULLY")
        print("=" * 60)

        po_count = db.query(POHeader).count()
        line_count = db.query(POLine).count()
        transaction_count = db.query(ReceiptInvoice).count()

        print(f"Purchase Orders : {po_count}")
        print(f"PO Lines        : {line_count}")
        print(f"Transactions    : {transaction_count}")
        print("=" * 60)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# RUN DIRECTLY
# ============================================================

if __name__ == "__main__":
    seed_database()