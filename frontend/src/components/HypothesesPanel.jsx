const CONFIDENCE_CLASS = { High: 'badge-green', Medium: 'badge-yellow', Low: 'badge-red' }

export default function HypothesesPanel({ data }) {
  if (data?.error) return <div className="panel-error">{data.error}</div>
  const hypotheses = data?.hypotheses ?? []

  return (
    <div>
      <p className="panel-subtitle">
        {hypotheses.length} hypotheses generated. None are confirmed — each requires testing.
      </p>
      <div className="hypothesis-list">
        {hypotheses.map((h, i) => (
          <div key={i} className="hypothesis-card">
            <div className="hypothesis-header">
              <div className="hypothesis-title">{h.hypothesis}</div>
              <span className={`badge ${CONFIDENCE_CLASS[h.confidence] ?? 'badge-gray'}`}>
                {h.confidence} confidence
              </span>
            </div>

            <div className="hypothesis-body">
              <div className="evidence-block evidence-for">
                <h4>Supporting Evidence</h4>
                {h.supporting_evidence.length > 0 ? (
                  <ul className="evidence-list">
                    {h.supporting_evidence.map((e, j) => <li key={j}>{e}</li>)}
                  </ul>
                ) : (
                  <p className="evidence-empty">No supporting evidence identified</p>
                )}
              </div>

              <div className="evidence-block evidence-against">
                <h4>Contradicting Evidence</h4>
                {h.contradicting_evidence.length > 0 ? (
                  <ul className="evidence-list">
                    {h.contradicting_evidence.map((e, j) => <li key={j}>{e}</li>)}
                  </ul>
                ) : (
                  <p className="evidence-empty">No contradicting evidence identified</p>
                )}
              </div>

              <div className="recommended-test">
                <strong>Recommended Test:</strong> {h.recommended_test}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}