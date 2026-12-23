import { useState } from 'react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import type { Deterministic, AssetRecord } from '../lib/types'

interface Props {
  deterministic: Deterministic
  rag_answer: string | null
  rag_verified: boolean
  rag_source: string
  rag_reason?: string | null
  retrieved: AssetRecord[]
}

export default function AnswerCard({
  deterministic, rag_answer, rag_verified, rag_source, rag_reason, retrieved,
}: Props) {
  const [showRaw, setShowRaw] = useState(false)
  const [showDebug, setShowDebug] = useState(false)

  const sourceLabel =
    rag_source === 'gemini' ? 'Gemini' :
    rag_source === 'groq' ? 'Groq' :
    rag_source === 'tfidf' ? 'TF-IDF' : 'None'
  const badgeClass = rag_verified ? 'bg-green-700 text-green-100' : 'bg-slate-700 text-slate-200'

  const citationIds = Array.from(new Set(
    [...(deterministic.records ?? []), ...(retrieved ?? [])]
      .map((r) => r["Asset ID"]).filter(Boolean)
  ))

  const filters = deterministic.filters ?? {}
  const activeFilters = Object.entries(filters).filter(([, v]) => v !== null && v !== undefined && v !== '')

  return (
    <div className="bg-slate-900 border border-slate-700 rounded-lg p-5 space-y-3">
      <div className="flex items-center justify-between gap-2">
        <h2 className="text-lg font-semibold">{deterministic.message}</h2>
        <span className={`text-xs px-2 py-1 rounded ${badgeClass}`}>
          {sourceLabel} {rag_verified ? '✓' : '—'}
        </span>
      </div>

      {deterministic.calculation && (
        <p className="text-sm text-slate-400">{deterministic.calculation}</p>
      )}

      {rag_answer && (
        <div className="prose prose-invert max-w-none text-sm">
          <Markdown remarkPlugins={[remarkGfm]}>{rag_answer}</Markdown>
        </div>
      )}

      {!rag_verified && rag_reason && (
        <p className="text-xs text-amber-400">RAG note: {rag_reason}</p>
      )}

      {citationIds.length > 0 && (
        <div className="flex flex-wrap gap-1 pt-1">
          {citationIds.map((id) => (
            <span key={id} className="text-xs px-2 py-0.5 bg-slate-800 border border-slate-700 rounded">
              {id}
            </span>
          ))}
        </div>
      )}

      <div className="flex gap-4 text-xs text-slate-500 pt-2">
        <button onClick={() => setShowDebug((v) => !v)} className="hover:text-slate-300">
          {showDebug ? 'Hide NLP debug' : 'Show NLP debug'}
        </button>
        <button onClick={() => setShowRaw((v) => !v)} className="hover:text-slate-300">
          {showRaw ? 'Hide raw' : 'Show raw'}
        </button>
      </div>

      {showDebug && (
        <div className="text-xs bg-slate-950 border border-slate-800 rounded p-3 space-y-1">
          <div><span className="text-slate-500">intent:</span> {deterministic.intent}</div>
          <div><span className="text-slate-500">confidence:</span> {deterministic.confidence?.toFixed?.(3) ?? deterministic.confidence}</div>
          <div><span className="text-slate-500">source:</span> {deterministic.source}</div>
          <div><span className="text-slate-500">total_matched:</span> {deterministic.total_matched}</div>
          {activeFilters.length > 0 && (
            <div>
              <span className="text-slate-500">filters:</span>{' '}
              {activeFilters.map(([k, v]) => `${k}=${v}`).join(', ')}
            </div>
          )}
        </div>
      )}

      {showRaw && (
        <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs overflow-auto">
          {JSON.stringify({ deterministic, rag_answer, rag_verified, rag_source, rag_reason, retrieved }, null, 2)}
        </pre>
      )}
    </div>
  )
}
