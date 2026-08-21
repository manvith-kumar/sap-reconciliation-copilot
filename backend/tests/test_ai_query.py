from app.ai.llm_service import LLMService
from app.ai.query_parser import QueryParser
from app.database.database import SessionLocal
from app.services.query_service import QueryService


def run_test(question: str):

    print("\n" + "=" * 70)
    print("QUESTION:")
    print(question)

    # --------------------------------------------------------
    # 1. Create LLM service
    # --------------------------------------------------------

    llm = LLMService()

    # --------------------------------------------------------
    # 2. Create query parser
    # --------------------------------------------------------

    parser = QueryParser(
        llm_service=llm
    )

    # --------------------------------------------------------
    # 3. Convert natural language into StructuredQuery
    # --------------------------------------------------------

    structured_query = parser.parse(
        question
    )

    print("\nSTRUCTURED QUERY:")
    print(
        structured_query.model_dump()
    )

    # --------------------------------------------------------
    # 4. Execute query against SQLite
    # --------------------------------------------------------

    db = SessionLocal()

    try:

        query_service = QueryService(db)

        result = query_service.execute(
            structured_query
        )

        print("\nDATABASE RESULTS:")
        print(
            "Rows:",
            result.row_count
        )

        for row in result.rows:
            print(row)

    finally:

        db.close()

    print("=" * 70)


if __name__ == "__main__":

    # Test 1
    run_test(
        "Which POs have unmatched receipts over ₹1,000?"
    )

    # Test 2
    run_test(
        "Show me information about PO1005"
    )