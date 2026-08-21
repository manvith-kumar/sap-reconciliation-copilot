import { useState } from "react";

function ChatInput({ onSend, disabled }) {
  const [question, setQuestion] = useState("");

  const handleSubmit = async (event) => {
    event.preventDefault();

    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || disabled) {
      return;
    }

    await onSend(trimmedQuestion);
    setQuestion("");
  };

  return (
    <form className="chat-input-container" onSubmit={handleSubmit}>
      <input
        type="text"
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        placeholder="Ask about purchase orders, receipts, invoices..."
        disabled={disabled}
      />

      <button
        type="submit"
        disabled={disabled || !question.trim()}
      >
        Send
      </button>
    </form>
  );
}

export default ChatInput;