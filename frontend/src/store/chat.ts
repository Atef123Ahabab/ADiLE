import { create } from 'zustand'
import type { RagAskResponse } from '../lib/types'

export interface ChatEntry {
  id: string
  question: string
  response: RagAskResponse
  at: number
}

interface ChatState {
  messages: ChatEntry[]
  addMessage: (question: string, response: RagAskResponse) => void
  clear: () => void
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [],
  addMessage: (question, response) =>
    set((s) => ({
      messages: [
        ...s.messages,
        {
          id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
          question,
          response,
          at: Date.now(),
        },
      ],
    })),
  clear: () => set({ messages: [] }),
}))
