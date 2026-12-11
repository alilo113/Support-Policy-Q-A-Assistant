export default function Topbar() {
  return (
    <header className="topbar">
      <div className="breadcrumb">
        <span>Workspace</span>
        <span className="breadcrumb-separator">/</span>
        <strong>Ask Finch</strong>
      </div>
      <div className="topbar-actions">
        <span className="secure-label">
          <svg viewBox="0 0 16 16" aria-hidden="true">
            <path d="M4.5 7V5.4a3.5 3.5 0 0 1 7 0V7M3.5 7h9v6h-9z" />
          </svg>
          Secure workspace
        </span>
        <button className="icon-button notification-button" aria-label="Notifications">
          <svg viewBox="0 0 20 20" aria-hidden="true">
            <path d="M15.5 7.8a5.5 5.5 0 0 0-11 0c0 6-2 6-2 7.2h15c0-1.2-2-1.2-2-7.2ZM8 17h4" />
          </svg>
          <span className="notification-dot" />
        </button>
      </div>
    </header>
  );
}
