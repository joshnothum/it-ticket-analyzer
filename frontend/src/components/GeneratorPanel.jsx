import { useState } from 'react'
import './GeneratorPanel.css'

export default function GeneratorPanel({ onIncomingGenerated }) {
  const [batchCount, setBatchCount] = useState(10)
  const [generatingBatch, setGeneratingBatch] = useState(false)
  const [generatingIncoming, setGeneratingIncoming] = useState(false)
  const [batchResult, setBatchResult] = useState(null)
  const [incomingResult, setIncomingResult] = useState(null)
  const [error, setError] = useState(null)

  async function handleGenerateBatch() {
    setError(null)
    setBatchResult(null)
    setGeneratingBatch(true)

    try {
      const response = await fetch('/api/generate/tickets', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ count: batchCount }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.error || 'Generation failed')
      setBatchResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setGeneratingBatch(false)
    }
  }

  async function handleGenerateIncoming() {
    setError(null)
    setIncomingResult(null)
    setGeneratingIncoming(true)

    try {
      const response = await fetch('/api/generate/incoming', { method: 'POST' })
      const data = await response.json()
      if (!response.ok) throw new Error(data.error || 'Generation failed')
      setIncomingResult(data.ticket)
      if (onIncomingGenerated) onIncomingGenerated(data.ticket)
    } catch (err) {
      setError(err.message)
    } finally {
      setGeneratingIncoming(false)
    }
  }

  return (
    <section className="generator-panel">
      <header className="section-header">
        <h2 className="section-title">Ticket Generator</h2>
        <p className="section-subtitle">
          Generate synthetic tickets via Ollama · Llama (runs locally)
        </p>
      </header>

      <div className="generator-body">
        {/* Batch generation */}
        <div className="generator-block">
          <h3 className="generator-block-title">Seed Vault</h3>
          <p className="generator-block-desc">
            Generate resolved tickets and add them directly to ChromaDB.
          </p>
          <div className="generator-row">
            <label className="field-label-inline" htmlFor="batch-count">Count</label>
            <input
              id="batch-count"
              type="number"
              className="generator-count-input"
              min={1}
              max={30}
              value={batchCount}
              onChange={e => setBatchCount(Number(e.target.value))}
              disabled={generatingBatch}
            />
            <button
              className="btn btn-secondary"
              onClick={handleGenerateBatch}
              disabled={generatingBatch || generatingIncoming}
            >
              {generatingBatch ? 'Generating...' : 'Generate & Ingest'}
            </button>
          </div>

          {batchResult && (
            <div className="generator-result">
              <span className="generator-result-ok">
                ✓ {batchResult.ingested} tickets added — vault now at {batchResult.vault_count.toLocaleString()}
              </span>
            </div>
          )}
        </div>

        <div className="generator-divider" />

        {/* Incoming ticket */}
        <div className="generator-block">
          <h3 className="generator-block-title">Demo Incoming Ticket</h3>
          <p className="generator-block-desc">
            Generate a new open ticket and pre-fill the intake form for a live similarity search demo.
          </p>
          <button
            className="btn btn-secondary"
            onClick={handleGenerateIncoming}
            disabled={generatingBatch || generatingIncoming}
          >
            {generatingIncoming ? 'Generating...' : 'Generate Incoming Ticket'}
          </button>

          {incomingResult && (
            <div className="generator-preview">
              <div className="generator-preview-label">Generated ticket</div>
              <strong className="generator-preview-title">{incomingResult.title}</strong>
              <p className="generator-preview-desc">{incomingResult.description}</p>
              <div className="generator-preview-meta">
                <span>{incomingResult.category?.replace('_', ' ')}</span>
                <span>·</span>
                <span>{incomingResult.submitter_department}</span>
                <span>·</span>
                <span>{incomingResult.priority}</span>
              </div>
            </div>
          )}
        </div>

        {error && (
          <div className="generator-error" role="alert">
            {error}
          </div>
        )}
      </div>
    </section>
  )
}
