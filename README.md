# SAP Reconciliation Copilot

AI-powered, SAP-style purchase order and reconciliation chatbot built with **FastAPI, SQLite, React, Vite, and natural-language query parsing**.

The application allows a user to ask questions about purchase orders, goods receipts, invoices, and reconciliation results through a chat interface. Questions are translated into structured filters and executed against mock SAP-style data stored in a queryable SQLite database.

---

## 📌 Project Overview

### Scenario

The project simulates a small SAP-style data reconciliation environment using mock purchase-order and receipt/invoice data.

A user can ask natural-language questions such as:

- How many purchase orders are there?
- Show me all purchase orders.
- Show me PO1007.
- Which POs are partially received?
- Which POs are fully received?
- Which POs have invoice mismatches?
- Which POs are not received?
- Which POs have unmatched receipts over ₹1,000?
- Show me receipts for PO1005.
- Show me invoices for PO1007.

The chatbot returns answers based on the actual records in the local database rather than generating unsupported information.

---

## 🎯 Requirements Covered

This project addresses the main evaluation requirements:

### 1. Load mock SAP-style tables into a queryable structure

The project uses a **SQLite database** containing SAP-style purchase-order, receipt, invoice, and reconciliation information.

### 2. Translate natural-language questions into queries

The `QueryParser` converts user questions into a structured query containing fields such as:

- Query type
- PO number
- Vendor
- Status
- Amount range
- Quantity range
- Document type
- Date range
- Sorting
- Limit

Example:

```text
User:
Which POs are fully received?

Structured query:
query_type = reconciliation
status = FULLY_RECEIVED
```

### 3. Return data-grounded answers

The backend executes structured queries against the SQLite database.

Answers are generated from returned database records. The chatbot does not invent purchase orders, vendors, amounts, dates, or reconciliation results.

### 4. Handle aggregate and multi-condition questions

The project supports questions involving conditions such as:

```text
Which POs have unmatched receipts over ₹1,000?
```

The system identifies reconciliation records with receipt/invoice differences exceeding the requested threshold and returns the matching POs.

---

# 🏗️ Architecture

```text
                    ┌─────────────────────┐
                    │     User / Browser  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   React + Vite UI   │
                    │     Frontend        │
                    └──────────┬──────────┘
                               │ HTTP
                               ▼
                    ┌─────────────────────┐
                    │      FastAPI        │
                    │      Backend        │
                    └──────────┬──────────┘
                               │
                ┌──────────────┴──────────────┐
                ▼                             ▼
       ┌─────────────────┐           ┌─────────────────┐
       │  Query Parser   │           │  Chat Service   │
       │ Natural Language│           │ Answer Builder  │
       └────────┬────────┘           └────────┬────────┘
                │                             │
                └──────────────┬──────────────┘
                               ▼
                    ┌─────────────────────┐
                    │    Query Service    │
                    │ Structured DB Query │
                    └──────────┬──────────┘
                               ▼
                    ┌─────────────────────┐
                    │ SQLite Database     │
                    │ Mock SAP Data       │
                    └─────────────────────┘
```

---

# 🛠️ Technology Stack

## Frontend

- React
- Vite
- JavaScript / JSX
- CSS
- Fetch API

## Backend

- Python
- FastAPI
- Uvicorn
- Pydantic

## Database

- SQLite
- SQLAlchemy

## AI / Query Processing

- Natural-language query parsing
- Structured query generation
- Optional LLM service integration
- Rule-based handling for supported SAP-style questions
- Data-grounded response generation

---

# 📁 Project Structure

```text
sap-reconciliation-copilot/
│
├── .gitignore
├── README.md
│
├── backend/
│   ├── .env.example
│   ├── README.md
│   ├── requirements.txt
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   │
│   │   ├── ai/
│   │   │   ├── llm_service.py
│   │   │   ├── prompt.py
│   │   │   └── query_parser.py
│   │   │
│   │   ├── database/
│   │   │   ├── database.py
│   │   │   ├── models.py
│   │   │   └── seed.py
│   │   │
│   │   ├── routes/
│   │   │   └── chat.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── schemas.py
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── chat_service.py
│   │   │   ├── query_service.py
│   │   │   └── reconciliation_service.py
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── helpers.py
│   │       └── validators.py
│   │
│   ├── data/
│   │   └── sap_reconciliation.db
│   │
│   └── tests/
│       ├── __init__.py
│       └── test_ai_query.py
│
├── docs/
│   ├── architecture.md
│   └── demo-script.md
│
└── frontend/
    ├── index.html
    ├── package.json
    ├── package-lock.json
    ├── vite.config.js
    │
    └── src/
        ├── App.jsx
        ├── index.css
        ├── main.jsx
        │
        ├── components/
        │   ├── Chat/
        │   │   ├── ChatInput.jsx
        │   │   ├── ChatMessage.jsx
        │   │   ├── ChatWindow.jsx
        │   │   └── SuggestedQuestions.jsx
        │   │
        │   ├── Common/
        │   │   ├── ErrorMessage.jsx
        │   │   ├── Header.jsx
        │   │   └── Loading.jsx
        │   │
        │   └── Dashboard/
        │       ├── Dashboard.jsx
        │       ├── ReconciliationTable.jsx
        │       └── StatCard.jsx
        │
        ├── pages/
        │   └── Home.jsx
        │
        └── services/
            └── api.js
```

---

# 🔄 How the System Works

## Step 1 — User enters a question

Example:

```text
Which POs are partially received?
```

## Step 2 — Frontend sends the question

The React frontend sends the question to the FastAPI backend.

## Step 3 — Query parsing

The backend converts the natural-language request into a structured query.

Example:

```text
query_type: reconciliation
status: PARTIALLY_RECEIVED
```

## Step 4 — Database query

The `QueryService` uses the structured query to retrieve matching records from SQLite.

## Step 5 — Reconciliation / grounding

The returned records are used to build the answer.

## Step 6 — Response shown in chat

Example:

```text
I found 4 reconciliation record(s):

- PO1002: PARTIALLY_RECEIVED
- PO1006: PARTIALLY_RECEIVED
- PO1007: PARTIALLY_RECEIVED
- PO1009: PARTIALLY_RECEIVED
```

---

# 📊 Mock SAP Data

The current database contains **10 purchase orders**.

Example records include:

| PO | Vendor | Amount | Status |
|---|---|---:|---|
| PO1001 | ABC Supplies | ₹105,000 | FULLY_RECEIVED |
| PO1002 | XYZ Industries | ₹200,000 | PARTIALLY_RECEIVED |
| PO1003 | PQR Technologies | ₹90,000 | NOT_RECEIVED |
| PO1004 | Global Components | ₹25,000 | RECEIPT_MISMATCH |
| PO1005 | Metro Office Solutions | ₹42,500 | INVOICE_MISMATCH |
| PO1006 | ABC Supplies | ₹180,000 | PARTIALLY_RECEIVED |
| PO1007 | XYZ Industries | ₹250,000 | PARTIALLY_RECEIVED |
| PO1008 | PQR Technologies | ₹57,600 | FULLY_RECEIVED |
| PO1009 | Global Components | ₹24,000 | PARTIALLY_RECEIVED |
| PO1010 | Metro Office Solutions | ₹97,000 | FULLY_RECEIVED |

---

# 🔍 Example Queries and Results

## Count purchase orders

### Query

```text
How many purchase orders are there?
```

### Result

```text
There are 10 purchase orders in the SAP database.
```

---

## Find partially received POs

### Query

```text
Which POs are partially received?
```

### Result

```text
PO1002
PO1006
PO1007
PO1009
```

---

## Find fully received POs

### Query

```text
Which POs are fully received?
```

The reconciliation layer identifies the matching records:

```text
PO1001
PO1008
PO1010
```

Some POs contain multiple line items, so reconciliation queries can return multiple database rows for the same PO.

---

## Find invoice mismatches

### Query

```text
Which POs have invoice mismatches?
```

### Result

```text
PO1005
```

The database shows:

```text
Ordered amount:  ₹42,500
Received amount: ₹42,500
Invoiced amount: ₹47,500

Difference: ₹-5,000
Status: INVOICE_AMOUNT_MISMATCH
```

---

## Multi-condition reconciliation query

### Query

```text
Which POs have unmatched receipts over ₹1,000?
```

### Result

```text
PO1005: difference ₹-5,000.00
PO1007: difference ₹50,000.00
```

This demonstrates the project's ability to process a question involving a monetary threshold and reconciliation conditions.

---

# 🚀 Running the Project Locally

## Prerequisites

Install:

- Python 3.10+
- Node.js
- npm
- Git

---

# ⚙️ Backend Setup

Open a terminal in the project root.

```powershell
cd backend
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Start the backend:

```powershell
uvicorn app.main:app --reload
```

The backend will run at:

```text
http://127.0.0.1:8000
```

FastAPI documentation is available at:

```text
http://127.0.0.1:8000/docs
```

---

# 💻 Frontend Setup

Open another terminal.

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start Vite:

```powershell
npm run dev
```

The frontend will normally run at:

```text
http://localhost:5173/
```

Open that address in your browser.

---

# 🔌 Running Both Services

Two terminals are recommended.

### Terminal 1 — Backend

```powershell
cd C:\Users\manvi\projects\sap-reconciliation-copilot\backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

### Terminal 2 — Frontend

```powershell
cd C:\Users\manvi\projects\sap-reconciliation-copilot\frontend
npm run dev
```

Then open:

```text
http://localhost:5173/
```

---

# 🧪 Testing Query Translation

The query parser can be tested directly.

Example:

```powershell
python -c "from app.ai.query_parser import QueryParser; q=QueryParser().parse('Which POs are fully received?'); print(q.model_dump())"
```

Expected structured output includes:

```text
query_type = reconciliation
status = FULLY_RECEIVED
```

Another example:

```powershell
python -c "from app.ai.query_parser import QueryParser; q=QueryParser().parse('Which POs have invoice mismatches?'); print(q.model_dump())"
```

Expected:

```text
query_type = reconciliation
status = INVOICE_AMOUNT_MISMATCH
```

---

# 🗄️ Database Testing

The query service can be tested directly against SQLite.

Example:

```powershell
python -c "from app.database.database import SessionLocal; from app.services.query_service import QueryService; from app.schemas.schemas import StructuredQuery, QueryFilters; db=SessionLocal(); q=StructuredQuery(query_type='reconciliation', filters=QueryFilters(status='PARTIALLY_RECEIVED')); r=QueryService(db).execute(q); print('Rows:', r.row_count); [print(x) for x in r.rows]; db.close()"
```

This verifies that the structured query produces actual database records.

---

# 🧠 Grounded Response Design

A key design goal is preventing hallucinated SAP information.

The response flow is:

```text
Natural-language question
          ↓
Structured query
          ↓
Database query
          ↓
Actual database rows
          ↓
Grounded answer
```

The system does not rely on an LLM to invent the final business data.

For example, if a PO does not exist in the database, the system should not fabricate its vendor, amount, date, or status.

---

# ⚠️ Ambiguous Questions

The system can identify questions that do not contain enough information.

For example:

```text
Tell me about it
```

does not specify which purchase order, receipt, invoice, or reconciliation record is required.

Instead of guessing, the chatbot asks the user to clarify.

Example response:

```text
Could you specify which purchase order, receipt, invoice, or reconciliation information you would like to see?
```

This supports the requirement for handling ambiguous or underspecified questions.

---

# 🔐 Environment Variables

Environment files are intentionally excluded from Git through `.gitignore`.

Use the example file:

```text
backend/.env.example
```

Create a local environment file when required:

```text
backend/.env
```

Do not commit secrets, API keys, passwords, or private credentials.

---

# 🧹 Git / Repository Hygiene

The repository excludes generated and machine-specific files such as:

```text
__pycache__/
*.pyc
venv/
.venv/
node_modules/
dist/
.vite/
.env
```

The project keeps:

```text
.env.example
```

so another developer can understand which environment configuration is expected without exposing secrets.

---

# 📚 Documentation

Additional project documentation is available in:

```text
docs/architecture.md
docs/demo-script.md
```

The backend also contains:

```text
backend/README.md
```

---

# 🎥 Suggested Demo Flow

For a project demonstration, use the following sequence:

### 1. Show total POs

```text
How many purchase orders are there?
```

### 2. Show a specific PO

```text
Show me PO1007
```

### 3. Check partial receipts

```text
Which POs are partially received?
```

### 4. Check fully received POs

```text
Which POs are fully received?
```

### 5. Check invoice mismatches

```text
Which POs have invoice mismatches?
```

### 6. Demonstrate multi-condition querying

```text
Which POs have unmatched receipts over ₹1,000?
```

### 7. Demonstrate receipt retrieval

```text
Show me receipts for PO1005
```

### 8. Demonstrate invoice retrieval

```text
Show me invoices for PO1005
```

### 9. Demonstrate ambiguity handling

```text
Tell me about it
```

The chatbot should request clarification rather than guessing.

---

# ✅ Current Project Status

The core SAP-style reconciliation chatbot is implemented with:

- [x] Mock SAP-style data
- [x] SQLite database
- [x] FastAPI backend
- [x] React frontend
- [x] Natural-language query parsing
- [x] Structured database queries
- [x] Purchase-order lookup
- [x] Purchase-order listing
- [x] Purchase-order counting
- [x] Partial-receipt detection
- [x] Full-receipt detection
- [x] Invoice-mismatch detection
- [x] Not-received detection
- [x] Receipt lookup
- [x] Invoice lookup
- [x] Multi-condition reconciliation query
- [x] Data-grounded responses
- [x] Ambiguous-question handling
- [x] FastAPI Swagger documentation
- [x] React/Vite chat interface
- [x] GitHub-ready repository structure

---

# 📌 Limitations

This is a **mock SAP-style demonstration project** and is not connected to a live SAP system.

The data is local mock data intended to demonstrate:

- Natural-language query translation
- Database querying
- Reconciliation logic
- Grounded chatbot responses
- Frontend/backend integration

It should not be used as a production SAP integration without additional authentication, authorization, security, data validation, SAP APIs/connectors, monitoring, and deployment infrastructure.

---

# 👨‍💻 Project

**SAP Reconciliation Copilot**

AI-powered purchase order and reconciliation assistant.

Built as a demonstration of natural-language querying over SAP-style business data.
