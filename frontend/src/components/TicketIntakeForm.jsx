import { useState, useEffect } from 'react'
import './TicketIntakeForm.css'

export default function TicketIntakeForm({ onResults, onLoading, prefillTicket, onPrefillConsumed }) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')

  // When a generated incoming ticket is passed in, pre-fill the form
  useEffect(() => {
    if (prefillTicket) {
      setTitle(prefillTicket.title || '')
      setDescription(prefillTicket.description || '')
      if (onPrefillConsumed) onPrefillConsumed()
    }
  }, [prefillTicket])
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(event) {
    event.preventDefault()
    setError(null)
    setSubmitting(true)
    onLoading(true)

    try {
      const response = await fetch('/api/tickets/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: title.trim(), description: description.trim() }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Analysis failed')
      }

      onResults(data)
    } catch (err) {
      setError(err.message)
      onResults(null)
    } finally {
      setSubmitting(false)
      onLoading(false)
    }
  }

  function handleFillDemo() {
    setTitle('CaseWare engagement file fails to open after Windows update')
    setDescription(
      'After installing the latest Windows security update, CaseWare no longer opens engagement files. ' +
      'Double-clicking the file shows a brief loading spinner, then nothing happens. ' +
      'Restarting CaseWare and the machine has not resolved the issue.'
    )
  }

  return (
    <section className="intake-form-section">
      <header className="section-header">
        <h2 className="section-title">Submit Ticket</h2>
        <p className="section-subtitle">
          Describe the issue — we'll find similar resolved tickets automatically.
        </p>
      </header>

      <form className="intake-form" onSubmit={handleSubmit}>
        <div className="field-group">
          <label className="field-label" htmlFor="ticket-title">
            Issue Title
          </label>
          <input
            id="ticket-title"
            className="field-input"
            type="text"
            placeholder="e.g. VPN drops after laptop sleep"
            value={title}
            onChange={e => setTitle(e.target.value)}
            required
            disabled={submitting}
            maxLength={200}
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="ticket-description">
            Description
          </label>
          <textarea
            id="ticket-description"
            className="field-textarea"
            placeholder="Describe the issue in detail — when it happens, what you've tried, any error messages..."
            value={description}
            onChange={e => setDescription(e.target.value)}
            required
            disabled={submitting}
            rows={6}
            maxLength={2000}
          />
        </div>

        {error && (
          <div className="intake-error" role="alert">
            {error}
          </div>
        )}

        <div className="intake-actions">
          <button
            type="button"
            className="btn btn-ghost"
            onClick={handleFillDemo}
            disabled={submitting}
          >
            Fill demo
          </button>
          <button
            type="submit"
            className="btn btn-primary"
            disabled={submitting || !title.trim() || !description.trim()}
          >
            {submitting ? 'Analyzing...' : 'Find Similar Tickets'}
          </button>
        </div>
      </form>
    </section>
  )
}
