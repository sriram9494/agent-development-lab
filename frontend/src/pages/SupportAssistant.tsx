import { useRef, useState } from "react";
import type { FormEvent, KeyboardEvent } from "react";
import ChatWindow from "../components/ChatWindow";
import {
  sendSupportMessage,
  troubleshootPipelineMessage,
} from "../services/api";
import type { ChatMessageData } from "../types/chat";

type AssistantMode = "support" | "pipeline";

const suggestedQuestions: Record<AssistantMode, string[]> = {
  support: [
    "How do I reset my password?",
    "I need help with my account",
    "Where can I find my order?",
  ],
  pipeline: [
    "Permission denied while writing to storage",
    "Connection refused to the database",
    "Pipeline process ran out of memory",
  ],
};

const SupportAssistant = (): React.JSX.Element => {
  const [messages, setMessages] = useState<ChatMessageData[]>([
    {
      id: 0,
      role: "assistant",
      content:
        "Hi there! I'm your support assistant. Tell me what you need help with and I'll do my best to point you in the right direction.",
    },
  ]);
  const [draft, setDraft] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState("");
  const [retryMessage, setRetryMessage] = useState("");
  const [mode, setMode] = useState<AssistantMode>("support");
  const nextMessageId = useRef(1);

  async function sendMessage(text: string, appendUserMessage = true): Promise<void> {
    const message = text.trim();
    if (!message || isSending) return;

    if (appendUserMessage) {
      setMessages((currentMessages) => [
        ...currentMessages,
        { id: nextMessageId.current++, role: "user", content: message },
      ]);
      setDraft("");
    }

    setError("");
    setRetryMessage("");
    setIsSending(true);

    try {
      const reply =
        mode === "pipeline"
          ? await troubleshootPipelineMessage(message)
          : await sendSupportMessage(message);
      setMessages((currentMessages) => [
        ...currentMessages,
        { id: nextMessageId.current++, role: "assistant", content: reply },
      ]);
    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Support service returned an unexpected error.",
      );
      setRetryMessage(message);
    } finally {
      setIsSending(false);
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>): void {
    event.preventDefault();
    void sendMessage(draft);
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>): void {
    if (
      event.key === "Enter" &&
      !event.shiftKey &&
      !event.nativeEvent.isComposing
    ) {
      event.preventDefault();
      void sendMessage(draft);
    }
  }

  return (
    <main className="support-page">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Agent Development Lab home">
          <span className="brand-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none">
              <path
                d="M5 18.5 5.8 15A7.5 7.5 0 1 1 9 18.3L5 18.5Z"
                stroke="currentColor"
                strokeWidth="1.8"
                strokeLinejoin="round"
              />
              <path
                d="M9 10h6M9 13.5h4"
                stroke="currentColor"
                strokeWidth="1.8"
                strokeLinecap="round"
              />
            </svg>
          </span>
          <span>Support<span className="brand-light">desk</span></span>
        </a>
        <span className="topbar-label">CUSTOMER CARE</span>
      </header>

      <section className="support-content" aria-labelledby="page-title">
        <div className="page-heading">
          <p className="eyebrow">We’re here to help</p>
          <h1 id="page-title">How can we help?</h1>
          <p className="page-intro">
            Chat with our support assistant and get pointed in the right
            direction.
          </p>
        </div>

        <section className="chat-card" aria-label="Support chat">
          <div className="chat-header">
            <div className="assistant-avatar" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none">
                <path
                  d="M5 18.5 5.8 15A7.5 7.5 0 1 1 9 18.3L5 18.5Z"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  strokeLinejoin="round"
                />
                <path
                  d="M9 10h6M9 13.5h4"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  strokeLinecap="round"
                />
              </svg>
            </div>
            <div className="chat-identity">
              <h2>
                {mode === "pipeline"
                  ? "Pipeline RAG assistant"
                  : "Support assistant"}
              </h2>
              <p><span className="online-dot" /> Ready to chat</p>
            </div>
            <label className="mode-selector">
              <span className="sr-only">Assistant mode</span>
              <select
                value={mode}
                onChange={(event) =>
                  setMode(event.target.value as AssistantMode)
                }
                disabled={isSending}
              >
                <option value="support">Support</option>
                <option value="pipeline">Pipeline RAG</option>
              </select>
            </label>
            <span className="ai-badge">AI ASSISTANT</span>
          </div>

          <ChatWindow messages={messages} isSending={isSending} />

          {messages.length === 1 && (
            <div className="suggestions" aria-label="Suggested questions">
              <p>Try asking</p>
              <div className="suggestion-list">
                {suggestedQuestions[mode].map((question) => (
                  <button
                    className="suggestion"
                    key={question}
                    type="button"
                    onClick={() => void sendMessage(question)}
                    disabled={isSending}
                  >
                    {question}
                  </button>
                ))}
              </div>
            </div>
          )}

          {error && (
            <div className="request-error" role="alert">
              <p>{error}</p>
              {retryMessage && (
                <button
                  className="retry-button"
                  type="button"
                  onClick={() => void sendMessage(retryMessage, false)}
                  disabled={isSending}
                >
                  Try again
                </button>
              )}
            </div>
          )}

          <form className="composer" onSubmit={handleSubmit}>
            <label className="sr-only" htmlFor="support-message">
              Your message
            </label>
            <textarea
              id="support-message"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Write your message..."
              maxLength={4000}
              rows={1}
              disabled={isSending}
            />
            <div className="composer-footer">
              <span className="composer-hint">
                <span>{draft.length}/4000</span>
                <span className="hint-divider">·</span>
                Enter to send, Shift + Enter for a new line
              </span>
              <button
                className="send-button"
                type="submit"
                disabled={!draft.trim() || isSending}
                aria-label={isSending ? "Sending message" : "Send message"}
              >
                {isSending ? (
                  <span className="send-spinner" aria-hidden="true" />
                ) : (
                  <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                    <path
                      d="m21 3-7.2 18-3.5-7.3L3 10.2 21 3Z"
                      stroke="currentColor"
                      strokeWidth="1.8"
                      strokeLinejoin="round"
                    />
                    <path
                      d="M10.3 13.7 15 9"
                      stroke="currentColor"
                      strokeWidth="1.8"
                      strokeLinecap="round"
                    />
                  </svg>
                )}
              </button>
            </div>
          </form>
          <p className="privacy-note">
            Please don’t share sensitive personal or payment information.
          </p>
        </section>

        <footer className="page-footer">
          <span>Support is always one message away.</span>
          <span>Replies are AI-generated and may not always be accurate.</span>
        </footer>
      </section>
    </main>
  );
};

export default SupportAssistant;