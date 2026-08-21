import { useState } from "react";

import ChatMessage from "./ChatMessage";
import ChatInput from "./ChatInput";
import SuggestedQuestions from "./SuggestedQuestions";
import Loading from "../Common/Loading";

import { sendChatMessage } from "../../services/api";

function ChatWindow() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: "assistant",
      content:
        "Hello! I'm SAP Reconciliation Copilot. Ask me about purchase orders, receipts, invoices, or reconciliation.",
    },
  ]);

  const [loading, setLoading] = useState(false);

  const sendQuestion = async (question) => {
    if (!question.trim() || loading) {
      return;
    }

    const userMessage = {
      id: Date.now(),
      role: "user",
      content: question,
    };

    setMessages((previousMessages) => [
      ...previousMessages,
      userMessage,
    ]);

    setLoading(true);

    try {
      const result = await sendChatMessage(question);

      const assistantMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content: result.answer,
        data: result,
      };

      setMessages((previousMessages) => [
        ...previousMessages,
        assistantMessage,
      ]);
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content:
          `Sorry, I couldn't process your question. ${error.message}`,
      };

      setMessages((previousMessages) => [
        ...previousMessages,
        errorMessage,
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-container">

      <div className="chat-messages">
        {messages.map((message) => (
          <ChatMessage
            key={message.id}
            message={message}
          />
        ))}

        {loading && <Loading />}
      </div>

      {messages.length === 1 && !loading && (
        <SuggestedQuestions
          onSelect={sendQuestion}
          disabled={loading}
        />
      )}

      <ChatInput
        onSend={sendQuestion}
        disabled={loading}
      />

    </div>
  );
}

export default ChatWindow;