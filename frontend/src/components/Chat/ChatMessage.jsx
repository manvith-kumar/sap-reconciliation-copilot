function ChatMessage({ message }) {
  const isUser = message.role === "user";

  return (
    <div className={`message-row ${isUser ? "user-row" : "assistant-row"}`}>
      <div className={`message-bubble ${isUser ? "user-message" : "assistant-message"}`}>
        <div className="message-role">
          {isUser ? "You" : "SAP Copilot"}
        </div>

        <div className="message-content">
          {message.content}
        </div>
      </div>
    </div>
  );
}

export default ChatMessage;