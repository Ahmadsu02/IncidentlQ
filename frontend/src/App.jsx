import { useState } from 'react'
import IncidentForm from './components/IncidentForm'
import ResultsTabs from './components/ResultsTabs'
import { analyzeIncident } from './api'
import './App.css'

export default function App() {
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState(null)
  const [error, setError] = useState(null)

  const handleAnalyze = async (formData) => {
    setLoading(true)
    setError(null)
    setResults(null)
    try {
      const data = await analyzeIncident(formData)
      setResults(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-inner">
          <span className="header-logo">Incident<span>IQ</span></span>
          <div className="header-divider" />
          <span className="header-subtitle">AI-Powered Incident Response &amp; Root-Cause Analysis</span>
        </div>
      </header>

      <main className="main">
        <IncidentForm onSubmit={handleAnalyze} loading={loading} />

        {error && (
          <div className="banner banner-error">
            <span>Error: {error}</span>
          </div>
        )}

        {loading && (
          <div className="banner banner-loading">
            <div className="spinner" />
            <span>Analyzing incident — calling all 6 AI endpoints in parallel...</span>
          </div>
        )}

        {results && <ResultsTabs results={results} />}
      </main>
    </div>
  )
}