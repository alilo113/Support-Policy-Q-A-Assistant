import Brand from "./Brand";

type SidebarProps = {
  onNewChat: () => void;
};

export default function Sidebar({ onNewChat }: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="sidebar-top">
        <Brand />
        <button className="new-chat-button" onClick={onNewChat}>
          <span aria-hidden="true">＋</span> New conversation
        </button>
        <div className="sidebar-label">WORKSPACE</div>
        <nav className="side-nav" aria-label="Main navigation">
          <a className="nav-item active" href="#assistant" aria-current="page">
            <span className="nav-icon" aria-hidden="true">◉</span>
            <span>Ask Finch</span>
          </a>
          <a className="nav-item" href="#resources">
            <span className="nav-icon" aria-hidden="true">▤</span>
            <span>Knowledge base</span>
            <span className="nav-count">10</span>
          </a>
        </nav>

        <div className="sidebar-label recent-label">RECENT</div>
        <div className="recent-item">
          <span className="recent-dot" />
          <span>Transfer questions</span>
        </div>
      </div>

      <div className="sidebar-bottom">
        <div className="help-card">
          <span className="help-spark" aria-hidden="true">✳</span>
          <p>Answers grounded in your support policies.</p>
          <span className="source-count">10 trusted resources</span>
        </div>
        <button className="profile-button" aria-label="Account menu">
          <span className="profile-avatar">A</span>
          <span className="profile-copy">
            <strong>Alex Morgan</strong>
            <small>Support team</small>
          </span>
          <span className="profile-menu" aria-hidden="true">···</span>
        </button>
      </div>
    </aside>
  );
}
