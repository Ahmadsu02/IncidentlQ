export default function SummaryPanel({ data }) {
  if (data?.error) return <div className="panel-error">{data.error}</div>
  return (
    <div>
      <p className="panel-subtitle">
        AI-generated incident summary based strictly on the provided data. No speculation added.
      </p>
      <div className="summary-box">{data?.summary}</div>
    </div>
  )
}