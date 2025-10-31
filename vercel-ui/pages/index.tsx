import { useState } from 'react'

const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'

export default function Home() {
  const [text, setText] = useState('')
  const [symptom, setSymptom] = useState('')
  const [treated, setTreated] = useState<string>('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<string | null>(null)

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const body: any = {
        text: text || undefined,
        symptom: symptom || undefined,
      }
      if (treated === 'yes') body.treatment_completed = true
      if (treated === 'no') body.treatment_completed = false

      const res = await fetch(`${BACKEND_URL}/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      setResult(data)
    } catch (err: any) {
      setError(err?.message || 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main style={{ maxWidth: 720, margin: '40px auto', padding: 16 }}>
      <h1>LymeLink Agent</h1>
      <p>Find trials for PTLDS patients based on your main symptom.</p>

      <form onSubmit={onSubmit} style={{ display: 'grid', gap: 12 }}>
        <label>
          Main symptom
          <input
            type="text"
            value={symptom}
            onChange={(e) => setSymptom(e.target.value)}
            placeholder="e.g., joint pain, brain fog"
            style={{ width: '100%', padding: 8 }}
          />
        </label>
        <label>
          Have you completed antibiotics?
          <select
            value={treated}
            onChange={(e) => setTreated(e.target.value)}
            style={{ width: '100%', padding: 8 }}
          >
            <option value="">Select…</option>
            <option value="yes">Yes</option>
            <option value="no">No</option>
          </select>
        </label>
        <label>
          Optional details
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Add any relevant context"
            style={{ width: '100%', padding: 8, minHeight: 100 }}
          />
        </label>
        <button type="submit" disabled={loading} style={{ padding: 10 }}>
          {loading ? 'Finding trials…' : 'Run Agent'}
        </button>
      </form>

      {error && <p style={{ color: 'red' }}>Error: {error}</p>}

      {result && (
        <section style={{ marginTop: 24 }}>
          <h2>Summary</h2>
          <pre style={{ whiteSpace: 'pre-wrap' }}>
            {result.summary || 'No summary'}
          </pre>

          <h3>Trials</h3>
          <pre style={{ whiteSpace: 'pre-wrap' }}>
            {JSON.stringify(result.filtered_trials || [], null, 2)}
          </pre>
        </section>
      )}
    </main>
  )
}
