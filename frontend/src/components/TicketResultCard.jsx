import './TicketResultCard.css'

function ScoreBadge({ score }) {
  const percentage = Math.round(score * 100)
  const level = percentage >= 90 ? 'high' : percentage >= 75 ? 'medium' : 'low'

  return (
    <span className={`score-badge score-badge--${level}`} title="Cosine similarity score">
      {percentage}% match
    </span>
  )
}

function PriorityPip({ priority }) {
  return (
    <span className={`priority-pip priority-pip--${priority}`}>
      {priority}
    </span>
  )
}

export default function TicketResultCard({ match, rank }) {
  const {
    ticket_id,
    title,
    similarity_score,
    category,
    priority,
    submitter_department,
    resolution,
    resolution_steps,
    tags,
  } = match

  return (
    <article className="result-card">
      <div className="result-card-header">
        <div className="result-card-rank">#{rank}</div>
        <ScoreBadge score={similarity_score} />
      </div>

      <div className="result-card-meta">
        <span className="result-ticket-id">{ticket_id}</span>
        <span className="result-meta-divider">·</span>
        <span className="result-category">{category.replace('_', ' ')}</span>
        <span className="result-meta-divider">·</span>
        <span className="result-dept">{submitter_department}</span>
        <span className="result-meta-divider">·</span>
        <PriorityPip priority={priority} />
      </div>

      <h3 className="result-title">{title}</h3>

      {resolution && (
        <div className="result-resolution">
          <p className="result-resolution-summary">{resolution}</p>

          {resolution_steps && resolution_steps.length > 0 && (
            <ol className="result-steps">
              {resolution_steps.map((step, index) => (
                <li key={index} className="result-step">{step}</li>
              ))}
            </ol>
          )}
        </div>
      )}

      {tags && tags.length > 0 && (
        <div className="result-tags">
          {tags.map(tag => (
            <span key={tag} className="result-tag">{tag}</span>
          ))}
        </div>
      )}
    </article>
  )
}
