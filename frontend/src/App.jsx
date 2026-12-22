import { useState, useEffect, useRef } from "react";
import { Menu, CalendarDays } from "lucide-react";

import Sidebar from "./components/Sidebar";
import ChatMessage from "./components/ChatMessage";
import ChatInput from "./components/ChatInput";
import WelcomeScreen from "./components/WelcomeScreen";
import LoadingIndicator from "./components/LoadingIndicator";

import {
  sendMessage,
  checkHealth,
} from "./services/calendarApi";

const App = () => {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [connected, setConnected] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const bottomRef = useRef(null);
  const requestInProgress = useRef(false);

  useEffect(() => {
    const getHealth = async () => {
      try {
        const response = await checkHealth();

        setConnected(response.status === "healthy");
      } catch {
        setConnected(false);
      }
    };

    getHealth();

    const interval = setInterval(getHealth, 30000);

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  const handleSend = async (content) => {
    if (requestInProgress.current || !content.trim()) return;

    requestInProgress.current = true;

    const userMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content,
    };

    setMessages((previous) => [...previous, userMessage]);
    setLoading(true);

    try {
      const response = await sendMessage(content, timezone);

      const assistantMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.message,
        success: response.success,
        tools: response.tools_executed || [],
        data: response.data || [],
      };

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);

      setConnected(true);
    } catch (error) {
      let errorMessage = "Unable to process your request.";

      if (!error.response) {
        errorMessage =
          "Could not reach the backend or the request timed out. Check your calendar before retrying any scheduling operation.";
      } else if (typeof error.response.data?.detail === "string") {
        errorMessage = error.response.data.detail;
      } else if (error.response.status === 422) {
        errorMessage = "Invalid request. Please check your input.";
      }

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: errorMessage,
          success: false,
          tools: [],
          data: [],
        },
      ]);
    } finally {
      requestInProgress.current = false;
      setLoading(false);
    }
  };

  const handleNewChat = () => {
    if (requestInProgress.current) return;

    setMessages([]);
    setSidebarOpen(false);
  };

  return (
    <div className="app-layout">
      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <Sidebar
        onNewChat={handleNewChat}
        timezone={timezone}
        setTimezone={setTimezone}
        connected={connected}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="main-panel">
        <header className="header">
          <div className="header-left">
            <button
              className="icon-button mobile-menu"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar"
            >
              <Menu size={23} />
            </button>

            <CalendarDays size={20} />

            <h2>Calendar Assistant</h2>
          </div>

          <div className="agent-status">
            <span
              className={`status-dot ${connected ? "online" : "offline"}`}
            />
            {connected ? "API online" : "API offline"}
          </div>
        </header>

        <div className="chat-scroll">
          {messages.length === 0 ? (
            <WelcomeScreen onSuggestion={handleSend} />
          ) : (
            <div className="messages">
              {messages.map((message) => (
                <ChatMessage
                  key={message.id}
                  message={message}
                />
              ))}

              {loading && <LoadingIndicator />}

              <div ref={bottomRef} />
            </div>
          )}
        </div>

        <ChatInput
          onSend={handleSend}
          loading={loading}
        />
      </main>
    </div>
  );
};

export default App;