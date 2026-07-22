export default function TimelinePanel({ data }) {
  if (data?.error) return <div className="panel-error">{data.error}</div>
  const events = data?.events ?? []

  return (
    <div>
      <p className="panel-subtitle">
        {events.length} events extracted. Source indicates where each event was found in the input.
      </p>
      <div className="timeline">
        {events.map((ev, i) => (
          <div key={i} className="timeline-item">
            <div className="timeline-time">{ev.time}</div>
            <div className="timeline-right">
              <div className="timeline-event-text">{ev.event}</div>
              <span className="badge badge-gray">{ev.source}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}