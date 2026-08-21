const questions = [
  "Which POs have unmatched receipts over ₹1,000?",
  "Show me information about PO1005",
  "Which POs are fully received?",
  "Which POs are partially received?",
];

function SuggestedQuestions({ onSelect, disabled }) {
  return (
    <div className="suggested-questions">
      <p>Try asking:</p>

      <div className="suggestion-list">
        {questions.map((question) => (
          <button
            key={question}
            type="button"
            onClick={() => onSelect(question)}
            disabled={disabled}
          >
            {question}
          </button>
        ))}
      </div>
    </div>
  );
}

export default SuggestedQuestions;