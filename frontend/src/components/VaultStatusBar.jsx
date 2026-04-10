import { useEffect, useState } from 'react'
import './VaultStatusBar.css'

export default function VaultStatusBar() {
  const [vaultCount, setVaultCount] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetch('/api/tickets/list?limit=1')
      .then(res => res.json())
      .then(data => {
        // The list endpoint returns total count via the tickets array length,
        // but we need the full count — fetch without limit restriction.
        return fetch('/api/tickets/list?limit=10000')
      })
      .then(res => res.json())
      .then(data => {
        setVaultCount(data.total ?? 0)
        setLoading(false)
      })
      .catch(err => {
        setError('Vault unavailable')
        setLoading(false)
      })
  }, [])

  return (
    <div className="vault-status-bar">
      <span className="vault-label">Resolution Vault</span>
      <span className="vault-divider">—</span>
      {loading && <span className="vault-count vault-count--loading">loading...</span>}
      {error && <span className="vault-count vault-count--error">{error}</span>}
      {!loading && !error && (
        <span className="vault-count">
          {vaultCount.toLocaleString()} ticket{vaultCount !== 1 ? 's' : ''} indexed
        </span>
      )}
    </div>
  )
}
