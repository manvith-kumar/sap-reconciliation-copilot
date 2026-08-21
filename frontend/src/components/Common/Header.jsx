function Header() {
  return (
    <header className="app-header">
      <div>
        <h1>SAP Reconciliation Copilot</h1>

        <p>
          AI-powered purchase order and reconciliation assistant
        </p>
      </div>

      <div className="status">
        <span className="status-dot"></span>
        Backend Connected
      </div>
    </header>
  );
}

export default Header;