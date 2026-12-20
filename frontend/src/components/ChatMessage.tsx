import React from "react";
import type { ChatMessageData } from "../types/chat";

interface ChatMessageProps {
  message: ChatMessageData;
}

const ChatMessage = ({
  message,
}: ChatMessageProps): React.JSX.Element => {
  const isAssistant = message.role === "assistant";

  return (
    <article
      className={`message ${isAssistant ? "message-assistant" : "message-user"}`}
      aria-label={isAssistant ? "Support assistant" : "You"}
    >
      {isAssistant && (
        <span className="message-avatar" aria-hidden="true">
          S
        </span>
      )}
      <div className="message-body">
        <span className="message-author">{isAssistant ? "Support" : "You"}</span>
        <p>{message.content}</p>
      </div>
    </article>
  );
};

export default ChatMessage;