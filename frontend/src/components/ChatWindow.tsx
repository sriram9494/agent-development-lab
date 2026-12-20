import React, { useEffect, useRef } from "react";

import ChatMessage from "./ChatMessage";
import LoadingIndicator from "./LoadingIndicator";
import type { ChatMessageData } from "../types/chat";

interface ChatWindowProps {
  messages: ChatMessageData[];
  isSending: boolean;
}

const ChatWindow = ({
  messages,
  isSending,
}: ChatWindowProps): React.JSX.Element => {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isSending]);

  return (
    <div
      className="chat-messages"
      role="log"
      aria-label="Conversation"
      aria-live="polite"
      aria-relevant="additions"
    >
      {messages.map((message) => (
        <ChatMessage key={message.id} message={message} />
      ))}
      {isSending && <LoadingIndicator />}
      <div ref={messagesEndRef} />
    </div>
  );
};

export default ChatWindow;