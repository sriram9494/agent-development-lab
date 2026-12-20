import React from "react";

const LoadingIndicator = (): React.JSX.Element => {
  return (
    <div className="message message-assistant" role="status" aria-live="polite">
      <span className="message-avatar" aria-hidden="true">S</span>
      <div className="message-body">
        <span className="message-author">Support</span>
        <div className="typing-indicator" aria-label="Assistant is typing">
          <span />
          <span />
          <span />
        </div>
      </div>
    </div>
  );
};

export default LoadingIndicator;