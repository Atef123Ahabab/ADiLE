import { API_BASE } from './lib/apiBase'
import { useState } from 'react'
import axios from 'axios'
import { Sparkles, Send } from 'lucide-react'
import AnswerCard from './components/AnswerCard'
import ChatHistory from './components/ChatHistory'
import CsvUpload from './components/CsvUpload'
import ErrorState from './components/ErrorState'
import AssetTable from './components/AssetTable'
import { useChatStore } from './store/chat'
import type { RagAskResponse } from './lib/types'

type Mode = 'rag' | 'deterministic'

export default function App() {
  const [q, setQ] = useState('')
  const [hasUploaded, setHasUploaded] = useState(false)
  const [latest, setLatest] = useState<RagAskResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const [showUpload, setShowUpload] = useState(false)
  const [showTable, setShowTable] = useState(false)
  const [mode, setMode] = useState<Mode>('rag')
  const addMessage = useChatStore((s) => s.addMessage)
  const count = useChatStore((s) => s.messages.length)

  const ask = async () => {
    const question = q.trim()
    if (!question) return
    setLoading(true); setErr(null)
    try {
      const endpoint = mode === 'rag' ? `${API_BASE}/rag-ask` : `${API_BASE}/ask`
      const { data } = await axios.post<RagAskResponse>(endpoint, { question })
      // /ask returns only deterministic — normalise shape so AnswerCard works
      const normalised: RagAskResponse = 'deterministic' in data
        ? data
        : ({ deterministic: data, rag_available: false, rag_verified: false, rag_source: 'tfidf', rag_answer: null, rag_reason: null, retrieved: (data as any).records ?? [] } as RagAskResponse)
      setLatest(normalised)
      addMessage(question, normalised)
      setQ('')
    } catch (e: any) {
      setErr(e?.response?.data?.detail ?? e?.message ?? 'Request failed')
    } finally { setLoading(false) }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-8">
      <div className="max-w-3xl mx-auto space-y-6">
        <header className="flex items-center gap-3">
          <Sparkles className="w-6 h-6 text-blue-400" />
          <h1 className="text-2xl font-semibold">ADiLE — AI Asset Query</h1>
        </header>

        <div className="flex gap-2 items-center">
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && ask()}
            placeholder="e.g. What is the total acquisition value in Kuala Lumpur?"
            className="flex-1 bg-slate-900 border border-slate-700 rounded-lg px-4 py-3 outline-none focus:border-blue-500"
          />
          <button onClick={ask} disabled={loading}
            className="bg-blue-600 hover:bg-blue-500 disabled:opacity-50 rounded-lg px-5 py-3 flex items-center gap-2">
            <Send className="w-4 h-4" /> {loading ? 'Asking…' : 'Ask'}
          </button>
        </div>

        <div className="flex gap-4 text-xs">
          <button onClick={() => setMode(mode === 'rag' ? 'deterministic' : 'rag')}
            className="px-2 py-1 border border-slate-700 rounded hover:border-blue-500 text-slate-300">
            mode: <span className="font-mono">{mode}</span>
          </button>
          <button
            onClick={() => {
              setHasUploaded(true);
              setShowUpload((v) => !v);
            }}
            className="text-slate-400 hover:text-slate-200"
          >
            {showUpload ? 'Hide CSV upload' : 'Upload CSV'}
          </button>

        <button
          onClick={async () => {
            if (!confirm('Remove the uploaded CSV and reset the dataset to empty?')) return;
            try {
              const r = await fetch(`${API_BASE}/upload-csv`, { method: 'DELETE' });
              const j = await r.json();
              console.log('cleared:', j);
              setHasUploaded(false); setShowTable(false); window.location.reload();
            } catch (e) {
              console.error('Clear failed', e);
            }
          }}
          className="text-slate-400 hover:text-red-300"
        >
          Clear uploaded CSV
        </button>

          <button onClick={() => setShowTable((v) => { const n = !v; if (n) setHasUploaded(true); return n; })} className="text-slate-400 hover:text-slate-200">
            {showTable ? 'Hide asset table' : 'Show asset table'}
          </button>
        </div>

        {showUpload && <CsvUpload onUploaded={() => setHasUploaded(true)} />}
        {hasUploaded && <AssetTable />}
        {err && <ErrorState message={err} />}

        <ChatHistory />
        {count === 0 && latest && <AnswerCard {...latest} />}
      </div>
    </div>
  )
}
