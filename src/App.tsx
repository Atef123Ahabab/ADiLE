import { useState } from 'react'
import axios from 'axios'
import { Sparkles, Send, Database, Upload } from 'lucide-react'

function App() {
  const [q, setQ] = useState('')
  const [ans, setAns] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const ask = async () => {
    if (!q.trim()) return
    setLoading(true)
    try {
      const { data } = await axios.post('/api/rag-ask', { question: q })
      setAns(data)
    } catch (e: any) {
      setAns({ error: e.message })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-8">
      <div className="max-w-3xl mx-auto space-y-6">
        <header className="flex items-center gap-3">
          <Sparkles className="w-6 h-6 text-blue-400" />
          <h1 className="text-2xl font-semibold">ADiLE — AI Asset Query</h1>
        </header>

        <div className="flex gap-2">
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && ask()}
            placeholder="e.g. What is the total acquisition value in Kuala Lumpur?"
            className="flex-1 bg-slate-900 border border-slate-700 rounded-lg px-4 py-3 outline-none focus:border-blue-500"
          />
          <button
            onClick={ask}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-500 disabled:opacity-50 rounded-lg px-5 py-3 flex items-center gap-2"
          >
            <Send className="w-4 h-4" /> {loading ? 'Asking…' : 'Ask'}
          </button>
        </div>

        {ans && (
          <pre className="bg-slate-900 border border-slate-700 rounded-lg p-4 text-sm overflow-auto">
            {JSON.stringify(ans, null, 2)}
          </pre>
        )}
      </div>
    </div>
  )
}

export default App
