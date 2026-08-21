# System Architecture — SAP Reconciliation Copilot

## 1. Overview

SAP Reconciliation Copilot is a full-stack application that allows users to ask natural-language questions about SAP-style purchase orders, goods receipts, invoices, and reconciliation results.

The system is designed around one main principle:

> Natural-language questions are converted into structured queries and answered from the actual database records.

This keeps the responses data-grounded and reduces the risk of hallucinated answers.

---

## 2. High-Level Architecture

```text
┌──────────────────────────────────────────────────────────────┐
│                        USER / BROWSER                        │
│                                                              │
│                    React + Vite Frontend                     │
│                                                              │
│  Chat Interface → Chat Messages → Suggested Questions       │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               │ HTTP / REST
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                         FASTAPI BACKEND                      │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                    Chat Route                          │  │
│  │                 /api/chat or /chat                     │  │
│  └───────────────────────────┬────────────────────────────┘  │
│                              │                               │
│                              ▼                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                    Chat Service                        │  │
│  │  Coordinates parsing, query execution and responses   │  │
│  └───────────────────────────┬────────────────────────────┘  │
│                              │                               │
│                              ▼                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                    Query Parser                        │  │
│  │ Natural language → StructuredQuery                     │  │
│  └───────────────────────────┬────────────────────────────┘  │
│                              │                               │
│                              ▼                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                    Query Service                       │  │
│  │ StructuredQuery → Database query → Results             │  │
│  └───────────────────────────┬────────────────────────────┘  │
│                              │                               │
│                              ▼                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                  Reconciliation Service                │  │
│  │ Calculates PO/receipt/invoice reconciliation status    │  │
│  └───────────────────────────┬────────────────────────────┘  │
└──────────────────────────────┼───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                         DATA LAYER                            │
│                                                              │
│                  SQLite Database                              │
│                                                              │
│       Purchase Orders / Receipts / Invoices / Results        │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. Frontend Layer

The frontend is implemented using **React** and **Vite**.

### Main responsibilities

- Provide the chat interface.
- Accept natural-language questions.
- Display user and assistant messages.
- Display loading and error states.
- Provide suggested questions.
- Communicate with the backend API.

### Main frontend structure

```text
frontend/
├── index.html
├── package.json
├── vite.config.js
└── src/
    ├── App.jsx
    ├── main.jsx
    ├── index.css
    ├── components/
    │   ├── Chat/
    │   │   ├── ChatInput.jsx
    │   │   ├── ChatMessage.jsx
    │   │   ├── ChatWindow.jsx
    │   │   └── SuggestedQuestions.jsx
    │   ├── Common/
    │   │   ├── ErrorMessage.jsx
    │   │   ├── Header.jsx
    │   │   └── Loading.jsx
    │   └── Dashboard/
    │       ├── Dashboard.jsx
    │       ├── ReconciliationTable.jsx
    │       └── StatCard.jsx
    ├── pages/
    │   └── Home.jsx
    └── services/
        └── api.js
```

The frontend sends the user's question to the backend and renders the returned grounded answer.

---

## 4. API Layer

The backend uses **FastAPI**.

The chat route acts as the entry point for natural-language questions.

```text
User question
     │
     ▼
FastAPI chat endpoint
     │
     ▼
ChatService
```

FastAPI provides the HTTP interface between the React frontend and the Python application services.

---

## 5. AI / Query Translation Layer

The query parser is responsible for converting natural-language questions into a structured representation.

Example:

```text
User:
"Which POs are fully received?"
```

becomes conceptually:

```text
StructuredQuery
{
    query_type: "reconciliation",
    filters: {
        status: "FULLY_RECEIVED"
    }
}
```

Another example:

```text
User:
"Which POs have invoice mismatches?"
```

becomes:

```text
StructuredQuery
{
    query_type: "reconciliation",
    filters: {
        status: "INVOICE_AMOUNT_MISMATCH"
    }
}
```

The structured query provides a controlled interface between natural language and the database layer.

### Main file

```text
backend/app/ai/query_parser.py
```

Related AI files:

```text
backend/app/ai/
├── llm_service.py
├── prompt.py
└── query_parser.py
```

---

## 6. Schema Layer

The application uses **Pydantic models** to represent structured queries and their filters.

Main file:

```text
backend/app/schemas/schemas.py
```

The schema defines fields such as:

- PO number
- Vendor name
- Vendor ID
- Material ID
- Status
- Document type
- Minimum / maximum amount
- Minimum / maximum quantity
- Date range
- Aggregate
- Grouping
- Sorting
- Result limit
- Confidence
- Ambiguity

This gives the backend a predictable structure for executing user requests.

---

## 7. Query Service

The query service receives a `StructuredQuery` and executes the corresponding operation against the database.

Main file:

```text
backend/app/services/query_service.py
```

Conceptual flow:

```text
StructuredQuery
      │
      ▼
QueryService
      │
      ├── Apply filters
      ├── Apply status conditions
      ├── Apply amount / quantity conditions
      ├── Apply sorting / limits
      │
      ▼
Database
      │
      ▼
Query results
```

This layer is important for grounding because the final result comes from actual stored records rather than invented information.

---

## 8. Reconciliation Service

The reconciliation service handles the business logic for comparing:

- Ordered quantity
- Received quantity
- Invoiced quantity
- Ordered amount
- Received amount
- Invoiced amount

Main file:

```text
backend/app/services/reconciliation_service.py
```

The service can identify reconciliation states such as:

```text
MATCHED
FULLY_RECEIVED
PARTIALLY_RECEIVED
NOT_RECEIVED
INVOICE_AMOUNT_MISMATCH
RECEIPT_MISMATCH
```

Example:

```text
Ordered quantity:   5
Received quantity:  5
Invoiced quantity:  5

Ordered amount:     ₹42,500
Received amount:    ₹42,500
Invoiced amount:    ₹47,500
```

The result is an invoice amount mismatch because the invoice amount differs from the receipt amount.

---

## 9. Database Layer

The project uses **SQLite** as the local mock SAP data store.

Database file:

```text
backend/data/sap_reconciliation.db
```

Database-related code:

```text
backend/app/database/
├── database.py
├── models.py
└── seed.py
```

### Responsibilities

- Establish the database connection.
- Define SQLAlchemy models.
- Seed the mock SAP records.
- Provide data to the query and reconciliation services.

The database contains the mock purchase order, receipt, and invoice information used by the application.

---

## 10. End-to-End Request Flow

A typical request follows this path:

```text
1. User enters a question
          │
          ▼
2. React frontend sends question
          │
          ▼
3. FastAPI receives the request
          │
          ▼
4. ChatService processes the request
          │
          ▼
5. QueryParser interprets natural language
          │
          ▼
6. StructuredQuery is created
          │
          ▼
7. QueryService executes the query
          │
          ▼
8. Reconciliation logic is applied where required
          │
          ▼
9. Database records are returned
          │
          ▼
10. ChatService formats the result
          │
          ▼
11. FastAPI returns the answer
          │
          ▼
12. React displays the answer
```

---

## 11. Example: Multi-Condition Query

The project supports questions such as:

```text
"Which POs have unmatched receipts over ₹1,000?"
```

The system must consider more than one condition:

```text
Receipt/invoice difference exists
AND
Difference is greater than ₹1,000
```

For the current mock data, the application returns:

```text
PO1005 → difference ₹-5,000
PO1007 → difference ₹50,000
```

This demonstrates that the system can handle a multi-condition reconciliation question rather than only simple lookups.

---

## 12. Grounding Strategy

The application is designed so that answers are grounded in the database.

The key principle is:

```text
Natural Language
       ↓
Structured Query
       ↓
Database Execution
       ↓
Actual Records
       ↓
Formatted Answer
```

The response is therefore based on the records available in the mock SAP database.

For example, asking:

```text
Which POs have invoice mismatches?
```

produces the database-backed result:

```text
PO1005
INVOICE_AMOUNT_MISMATCH
Receipt/invoice difference: ₹-5,000
```

---

## 13. Ambiguity Handling

The structured query model includes fields for:

```text
confidence
ambiguous
clarification_question
```

These fields allow the application to represent situations where a natural-language question cannot be safely translated into a sufficiently precise query.

Instead of silently guessing, an ambiguous request can be represented as requiring clarification.

This supports the project requirement for handling ambiguous or underspecified questions.

---

## 14. Key Design Tradeoff

A major design tradeoff is **controlled query translation versus unrestricted natural-language flexibility**.

The application uses a structured query model rather than allowing arbitrary generated SQL.

### Advantage

- More predictable query execution.
- Easier validation.
- Lower risk of unsupported database operations.
- Better grounding in the available data model.

### Tradeoff

- The system supports a defined set of query types and filters.
- Very complex questions outside the supported schema may require additional parser logic.

For this project, reliability and data grounding are prioritized over unrestricted natural-language capabilities.

---

## 15. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React |
| Frontend tooling | Vite |
| Backend | Python |
| API framework | FastAPI |
| Database ORM | SQLAlchemy |
| Database | SQLite |
| Data validation | Pydantic |
| Data processing | Pandas |
| HTTP communication | HTTPX |
| Environment configuration | python-dotenv / pydantic-settings |

---

## 16. Project Structure

```text
sap-reconciliation-copilot/
│
├── backend/
│   ├── app/
│   │   ├── ai/
│   │   ├── database/
│   │   ├── routes/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   ├── data/
│   │   └── sap_reconciliation.db
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   ├── package.json
│   └── vite.config.js
│
├── docs/
│   ├── architecture.md
│   └── demo-script.md
│
├── README.md
└── .gitignore
```

---

## 17. Summary

SAP Reconciliation Copilot follows a layered architecture:

```text
React Frontend
      ↓
FastAPI API
      ↓
Chat Service
      ↓
Query Parser
      ↓
Structured Query
      ↓
Query / Reconciliation Services
      ↓
SQLite Database
      ↓
Grounded Response
```

This architecture separates the user interface, query interpretation, business logic, and data access layers. It provides a clear path from a natural-language SAP question to a verifiable answer based on the mock SAP data.
