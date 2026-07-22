// High severity = red (dangerous bias), Medium = yellow, Low = green (minor)
const SEVERITY_CLASS = { High: 'badge-red', Medium: 'badge-yellow', Low: 'badge-green' }

export default function BiasPanel({ data }) {
  if (data?.error) return <div className="panel-error">{data.error}</div>
  const { flags = [], overall_assessment = '' } = data ?? {}

  return (
    <div>
      {overall_assessment && (
        <div className="bias-overall">
          <div className="bias-overall-label">Overall Assessment</div>
          <div className="bias-overall-text">{overall_assessment}</div>
        </div>
      )}

      <p className="panel-subtitle">
        {flags.length} cognitive biases or logical fallacies identified in this investigation.
      </p>

      <div className="bias-list">
        {flags.map((flag, i) => (
          <div key={i} className="bias-card">
            <div className="bias-header">
              <div className="bias-name">{flag.bias_name}</div>
              <span className={`badge ${SEVERITY_CLASS[flag.severity] ?? 'badge-gray'}`}>
                {flag.severity} Risk
              </span>
            </div>
            <p className="bias-description">{flag.description}</p>
            <div className="bias-mitigation">
              <strong>Mitigation: </strong>{flag.how_to_mitigate}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}