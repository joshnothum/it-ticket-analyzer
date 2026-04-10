import './Header.css'

export default function Header({ vaultCount }) {
  return (
    <header className="header">
      <div className="header-inner">
        <div className="header-brand">
          <span className="header-firm">Accuracount Advisory Group</span>
          <h1 className="header-title">IT Ticket Analyzer</h1>
        </div>
        <div className="header-meta">
          <span className="header-tag">Semantic Similarity Search</span>
          <span className="header-tag">Gemini · ChromaDB</span>
        </div>
      </div>
    </header>
  )
}
