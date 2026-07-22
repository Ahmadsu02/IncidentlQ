import { useState } from 'react'
import { SAMPLE_DATA } from '../api'

const FIELDS = [
  { key: 'logs', label: 'Application Logs', placeholder: 'Paste server/application logs here...' },
  { key: 'error_traces', label: 'Error Traces', placeholder: 'Stack traces, exception messages...' },
  { key: 'deployment_notes', label: 'Deployment Notes', placeholder: 'Recent deployments, config changes, library updates...' },
  { key: 'user_complaints', label: 'User Complaints', placeholder: 'Support tickets, social media reports...' },
]

const EMPTY = { logs: '', error_traces: '', deployment_notes: '', user_complaints: '', description: '' }

export default function IncidentForm({ onSubmit, loading }) {
  const [form, setForm] = useState(EMPTY)

  const set = (key) => (e) => setForm(prev => ({ ...prev, [key]: e.target.value }))

  const handleSubmit = (e) => {
    e.preventDefault()
    onSubmit(form)
  }

  const isEmpty = Object.values(form).every(v => !v.trim())

  return (
    <form className="incident-form" onSubmit={handleSubmit}>
      <div className="form-header">
        <span className="form-title">Incident Data Input</span>
        <button type="button" className="btn btn-secondary" onClick={() => setForm(SAMPLE_DATA)}>
          Load Sample Incident
        </button>
      </div>

      <div className="form-grid">
        {FIELDS.map(({ key, label, placeholder }) => (
          <div key={key} className="form-field">
            <label htmlFor={key}>{label}</label>
            <textarea
              id={key}
              rows={6}
              value={form[key]}
              onChange={set(key)}
              placeholder={placeholder}
            />
          </div>
        ))}
      </div>

      <div className="form-field">
        <label htmlFor="description">Incident Description</label>
        <textarea
          id="description"
          rows={3}
          value={form.description}
          onChange={set('description')}
          placeholder="Brief description of what happened, when it started, and the impact..."
        />
      </div>

      <div className="form-actions">
        {!isEmpty && (
          <button type="button" className="btn btn-secondary" onClick={() => setForm(EMPTY)}>
            Clear
          </button>
        )}
        <button type="submit" className="btn btn-primary" disabled={loading || isEmpty}>
          {loading ? 'Analyzing...' : 'Analyze Incident'}
        </button>
      </div>
    </form>
  )
}