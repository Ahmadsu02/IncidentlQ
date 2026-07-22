import { useState } from 'react'
import SummaryPanel from './SummaryPanel'
import TimelinePanel from './TimelinePanel'
import HypothesesPanel from './HypothesesPanel'
import BiasPanel from './BiasPanel'
import ActionsPanel from './ActionsPanel'
import ReportPanel from './ReportPanel'

const TABS = [
  { id: 'summary',    label: 'Summary' },
  { id: 'timeline',   label: 'Timeline' },
  { id: 'hypotheses', label: 'Hypotheses' },
  { id: 'biases',     label: 'Bias Check' },
  { id: 'actions',    label: 'Next Actions' },
  { id: 'report',     label: 'Report' },
]

function count(tabId, results) {
  if (tabId === 'hypotheses') return results.hypotheses?.hypotheses?.length ?? 0
  if (tabId === 'biases')     return results.biases?.flags?.length ?? 0
  if (tabId === 'actions')    return results.actions?.actions?.length ?? 0
  return 0
}

export default function ResultsTabs({ results }) {
  const [active, setActive] = useState('summary')

  const panel = {
    summary:    <SummaryPanel    data={results.summary} />,
    timeline:   <TimelinePanel   data={results.timeline} />,
    hypotheses: <HypothesesPanel data={results.hypotheses} />,
    biases:     <BiasPanel       data={results.biases} />,
    actions:    <ActionsPanel    data={results.actions} />,
    report:     <ReportPanel     data={results.report} />,
  }

  return (
    <div className="results-section">
      <div className="tabs">
        {TABS.map(tab => {
          const n = count(tab.id, results)
          return (
            <button
              key={tab.id}
              className={`tab-btn ${active === tab.id ? 'active' : ''}`}
              onClick={() => setActive(tab.id)}
            >
              {tab.label}
              {n > 0 && <span className="tab-count">{n}</span>}
            </button>
          )
        })}
      </div>
      <div className="tab-content">
        {panel[active]}
      </div>
    </div>
  )
}