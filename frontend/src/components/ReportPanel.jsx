import { useState } from 'react'

export default function ReportPanel({ data }) {
  const [copied, setCopied] = useState(false)

  if (data?.error) return <div className="panel-error">{data.error}</div>
  const report = data?.report ?? ''

  const copy = () => {
    navigator.clipboard.writeText(report).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    })
  }

  return (
    <div>
      <div className="report-header">
        <p className="panel-subtitle">
          Professional postmortem draft. Review and verify all claims before sharing.
        </p>
        <button className="btn btn-secondary" onClick={copy}>
          {copied ? 'Copied!' : 'Copy Report'}
        </button>
      </div>
      <pre className="report-content">{report}</pre>
    </div>
  )
}