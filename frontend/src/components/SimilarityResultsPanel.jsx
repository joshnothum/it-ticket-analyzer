import TicketResultCard from './TicketResultCard'
import './SimilarityResultsPanel.css'

export default function SimilarityResultsPanel({ results, loading }) {
  if (loading) {
    return (
      <section className="results-panel results-panel--loading">
        <div className="results-loading">
          <span className="results-loading-dot" />
          <span className="results-loading-dot" />
          <span className="results-loading-dot" />
          <p>Searching resolution vault...</p>
        </div>
      </section>
    )
  }

  if (!results) {
    return (
      <section className="results-panel results-panel--empty">
        <div className="results-placeholder">
          <p className="results-placeholder-label">Resolution Matches</p>
          <p className="results-placeholder-hint">
            Submit a ticket on the left to surface similar resolved issues.
          </p>
        </div>
      </section>
    )
  }

  const { query_title, matches, total_matches, similarity_threshold } = results

  return (
    <section className="results-panel">
      <header className="results-header">
        <div>
          <h2 className="section-title">Similar Tickets</h2>
          <p className="results-query-label">
            Query: <em>{query_title}</em>
          </p>
        </div>
        <div className="results-summary">
          <span className="results-count">{total_matches}</span>
          <span className="results-count-label">
            {total_matches === 1 ? 'match' : 'matches'} above {Math.round(similarity_threshold * 100)}%
          </span>
        </div>
      </header>

      {total_matches === 0 ? (
        <div className="results-no-matches">
          <p>No resolved tickets found above the similarity threshold.</p>
          <p className="results-no-matches-hint">
            Try rephrasing the description, or seed the vault with more tickets via the Generator.
          </p>
        </div>
      ) : (
        <div className="results-list">
          {matches.map((match, index) => (
            <TicketResultCard key={match.ticket_id} match={match} rank={index + 1} />
          ))}
        </div>
      )}
    </section>
  )
}
