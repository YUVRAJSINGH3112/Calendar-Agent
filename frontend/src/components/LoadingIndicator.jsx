import { Bot } from "lucide-react";

const LoadingIndicator = () => {
  return (
    <div className="message assistant-message">
      <div className="avatar bot-avatar">
        <Bot size={21} />
      </div>

      <div className="message-body">
        <div className="message-author">Calendar AI</div>

        <div className="loading-content">
          <div className="loading-dots">
            <span />
            <span />
            <span />
          </div>

          <span>Processing your request...</span>
        </div>
      </div>
    </div>
  );
};

export default LoadingIndicator;