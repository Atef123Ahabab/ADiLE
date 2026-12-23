import { useChatStore } from '../store/chat'
import AnswerCard from './AnswerCard'

export default function ChatHistory() {
  const messages = useChatStore((s) => s.messages)
  const clear = useChatStore((s) => s.clear)
  if (!messages.length) return null
  return (
    <div className="space-y-6">
      <div className="flex justify-end">
        <button onClick={clear} className="text-xs text-slate-400 hover:text-slate-200">
          Clear history
        </button>
      </div>
      {messages.map((m) => (
        <div key={m.id} className="space-y-2">
          <div className="text-right">
            <span className="inline-block bg-blue-600/20 border border-blue-700 text-blue-200 rounded-lg px-3 py-2 text-sm">
              {m.question}
            </span>
          </div>
          <AnswerCard {...m.response} />
        </div>
      ))}
    </div>
  )
}
