import { useMemo, useState } from 'react'

const API_BASE = 'http://127.0.0.1:8000'

export default function App() {
  const sessionId = useMemo(() => crypto.randomUUID(), [])
  const [mode, setMode] = useState('explain')
  const [message, setMessage] = useState('')
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState('No file uploaded')
  const [useUploadedDoc, setUseUploadedDoc] = useState(true)

  async function sendMessage() {
    if (!message.trim()) return

    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message,
          mode,
          use_uploaded_doc: useUploadedDoc
        })
      })

      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Chat request failed')

      setHistory(data.history)
      setMessage('')
    } catch (error) {
      alert(error.message)
    } finally {
      setLoading(false)
    }
  }

  async function resetChat() {
    await fetch(`${API_BASE}/reset`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: sessionId })
    })
    setHistory([])
  }

  async function handleUpload(event) {
    const file = event.target.files?.[0]
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)

    setUploadStatus('Uploading...')
    try {
      const res = await fetch(`${API_BASE}/upload?session_id=${sessionId}`, {
        method: 'POST',
        body: formData
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Upload failed')
      setUploadStatus(`Uploaded: ${data.filename}`)
    } catch (error) {
      setUploadStatus(`Upload failed: ${error.message}`)
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h1>AI Thesis Assistant</h1>
        <p className="subtitle">Level 2 capstone starter with React + FastAPI + Gemini.</p>

        <label>
          Assistant mode
          <select value={mode} onChange={(e) => setMode(e.target.value)}>
            <option value="explain">Explain</option>
            <option value="rewrite">Rewrite academically</option>
            <option value="quiz">Quiz me</option>
            <option value="summarize">Summarize</option>
          </select>
        </label>

        <label>
          Upload thesis material (.pdf, .txt, .md)
          <input type="file" onChange={handleUpload} />
        </label>

        <label className="checkbox-row">
          <input
            type="checkbox"
            checked={useUploadedDoc}
            onChange={(e) => setUseUploadedDoc(e.target.checked)}
          />
          Use uploaded document as context
        </label>

        <div className="status-box">{uploadStatus}</div>

        <button className="secondary" onClick={resetChat}>Reset conversation</button>
      </aside>

      <main className="chat-panel">
        <div className="messages">
          {history.length === 0 ? (
            <div className="empty-state">
              <h2>Start your thesis session</h2>
              <p>Try asking for a summary, rewriting a paragraph, or generating study questions.</p>
            </div>
          ) : (
            history.map((item, index) => (
              <div key={index} className={`message ${item.role}`}>
                <strong>{item.role === 'user' ? 'You' : 'Assistant'}</strong>
                <p>{item.content}</p>
              </div>
            ))
          )}
        </div>

        <div className="composer">
          <textarea
            rows="5"
            placeholder="Ask something about your thesis, paste text to rewrite, or request quiz questions..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />
          <button onClick={sendMessage} disabled={loading}>
            {loading ? 'Thinking...' : 'Send'}
          </button>
        </div>
      </main>
    </div>
  )
}
