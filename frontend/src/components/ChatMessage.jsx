import { useState } from "react";
import {
  Bot,
  UserRound,
  Copy,
  Check,
  Wrench,
  ChevronDown,
  AlertCircle,
} from "lucide-react";

import ReactMarkdown from "react-markdown";

const ChatMessage = ({ message }) => {
  const [copied, setCopied] = useState(false);
  const [showDetails, setShowDetails] = useState(false);

  const isUser = message.role === "user";

  const copyMessage = async () => {
    try {
      await navigator.clipboard.writeText(message.content);

      setCopied(true);

      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  return (
    <div className={`message ${isUser ? "user-message" : "assistant-message"}`}>
      <div className={`avatar ${isUser ? "user-avatar" : "bot-avatar"}`}>
        {isUser ? <UserRound size={19} /> : <Bot size={21} />}
      </div>

      <div className="message-body">
        <div className="message-author">
          {isUser ? "You" : "Calendar AI"}
        </div>

        <div className="message-content">
          {isUser ? (
            <p>{message.content}</p>
          ) : (
            <ReactMarkdown>{message.content}</ReactMarkdown>
          )}
        </div>

        {message.success === false && (
          <div className="message-warning">
            <AlertCircle size={15} />
            Request not completed
          </div>
        )}

        {!isUser && message.tools?.length > 0 && (
          <div className="tool-container">
            <div className="tool-label">
              <Wrench size={14} />
              Tools executed
            </div>

            <div className="tool-list">
              {message.tools.map((tool, index) => (
                <span className="tool-chip" key={`${tool}-${index}`}>
                  {tool.replaceAll("_", " ")}
                </span>
              ))}
            </div>
          </div>
        )}

        {!isUser && message.data?.length > 0 && (
          <>
            <button
              className="details-button"
              onClick={() => setShowDetails(!showDetails)}
            >
              <ChevronDown size={15} />
              {showDetails ? "Hide execution details" : "View execution details"}
            </button>

            {showDetails && (
              <pre className="execution-data">
                {JSON.stringify(message.data, null, 2)}
              </pre>
            )}
          </>
        )}

        {!isUser && (
          <button
            className="copy-button"
            onClick={copyMessage}
            title="Copy response"
          >
            {copied ? <Check size={15} /> : <Copy size={15} />}
            {copied ? "Copied" : "Copy"}
          </button>
        )}
      </div>
    </div>
  );
};

export default ChatMessage;