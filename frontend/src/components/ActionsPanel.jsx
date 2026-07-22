// High priority = red (urgent), Medium = yellow, Low = blue
const PRIORITY_CLASS = { High: 'badge-red', Medium: 'badge-yellow', Low: 'badge-blue' }

export default function ActionsPanel({ data }) {
  if (data?.error) return <div className="panel-error">{data.error}</div>
  const { actions = [], open_questions = [] } = data ?? {}

  return (
    <div>
      <p className="panel-subtitle">
        {actions.length} evidence-based debugging steps, ordered by priority.
      </p>

      <div className="action-list">
        {actions.map((a, i) => (
          <div key={i} className="action-card">
            <div className="action-priority">
              <span className={`badge ${PRIORITY_CLASS[a.priority] ?? 'badge-gray'}`}>
                {a.priority}
              </span>
            </div>
            <div className="action-body">
              <div className="action-text">{a.action}</div>
              <div className="action-rationale">{a.rationale}</div>
              <div className="action-hypothesis">Tests: {a.linked_hypothesis}</div>
            </div>
          </div>
        ))}
      </div>

      {open_questions.length > 0 && (
        <div className="open-questions-section">
          <h3>Open Questions</h3>
          <ul className="open-questions-list">
            {open_questions.map((q, i) => <li key={i}>{q}</li>)}
          </ul>
        </div>
      )}
    </div>
  )
}