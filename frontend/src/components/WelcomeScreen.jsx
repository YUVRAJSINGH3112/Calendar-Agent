import {
  CalendarDays,
  Plus,
  CalendarCheck,
  Globe,
  X,
} from "lucide-react";

const Sidebar = ({
  onNewChat,
  timezone,
  setTimezone,
  connected,
  open,
  onClose,
}) => {
  return (
    <aside className={`sidebar ${open ? "sidebar-open" : ""}`}>
      <div className="brand">
        <div className="brand-icon">
          <CalendarDays size={24} />
        </div>

        <div>
          <h2>Calendar AI</h2>
          <p>Intelligent scheduling</p>
        </div>

        <button className="mobile-close icon-button" onClick={onClose}>
          <X size={20} />
        </button>
      </div>

      <button className="new-chat" onClick={onNewChat}>
        <Plus size={18} />
        New conversation
      </button>

      <div className="sidebar-section">
        <span className="section-label">INTEGRATIONS</span>

        <div className="integration">
          <CalendarCheck size={20} />

          <div>
            <strong>Google Calendar</strong>
            <p>Calendar integration</p>
          </div>
        </div>
      </div>

      <div className="sidebar-section">
        <span className="section-label">PREFERENCES</span>

        <div className="timezone-label">
          <Globe size={16} />
          Timezone
        </div>

        <select
          value={timezone}
          onChange={(e) => setTimezone(e.target.value)}
        >
          <option value="Asia/Kolkata">India (IST)</option>
          <option value="America/New_York">New York</option>
          <option value="America/Los_Angeles">Los Angeles</option>
          <option value="Europe/London">London</option>
          <option value="Asia/Dubai">Dubai</option>
          <option value="Asia/Singapore">Singapore</option>
          <option value="UTC">UTC</option>
        </select>
      </div>

      <div className="sidebar-footer">
        <div className="connection-status">
          <span
            className={`status-dot ${connected ? "online" : "offline"}`}
          />

          {connected ? "Backend online" : "Backend offline"}
        </div>

        <p>Powered by Gemini & LangChain</p>
      </div>
    </aside>
  );
};

export default Sidebar;