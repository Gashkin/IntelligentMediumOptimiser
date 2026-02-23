export default function RecommendationCard({ title, reason, url, score }) {
  return (
    <div className="recommendation-card">
      <div className="card-header">
        <h3>{title}</h3>
        {score !== undefined && <span className="match-score">{score}% Match</span>}
      </div>
      <p>
        <strong>Why this fits:</strong> {reason}
      </p>
      <a href={url} target="_blank" rel="noopener noreferrer">
        Read on Medium
      </a>
    </div>
  )
}