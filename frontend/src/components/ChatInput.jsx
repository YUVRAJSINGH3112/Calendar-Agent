import { useState, useRef } from "react";
import { ArrowUp } from "lucide-react";

const ChatInput = ({ onSend, loading }) => {
  const [input, setInput] = useState("");
  const textareaRef = useRef(null);

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!input.trim() || loading) return;

    onSend(input.trim());
    setInput("");

    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  };

  const handleChange = (e) => {
    setInput(e.target.value);

    e.target.style.height = "auto";
    e.target.style.height = `${Math.min(e.target.scrollHeight, 160)}px`;
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="input-container">
      <form className="chat-input" onSubmit={handleSubmit}>
        <textarea
          ref={textareaRef}
          value={input}
          onChange={handleChange}
          onKeyDown={handleKeyDown}
          placeholder="Ask anything about your calendar..."
          rows={1}
          maxLength={5000}
          disabled={loading}
        />

        <button
          className="send-button"
          type="submit"
          disabled={!input.trim() || loading}
          aria-label="Send message"
        >
          <ArrowUp size={22} />
        </button>
      </form>

      <p className="input-footer">
        Calendar AI can make mistakes. Verify important meeting details.
      </p>
    </div>
  );
};

export default ChatInput;