import { API_BASE } from './apiBase'
import axios from 'axios'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
    'ngrok-skip-browser-warning': 'true',
  }
})

export interface AskResponse {
  success: boolean
  intent: 'count' | 'sum' | 'list' | 'unknown'
  confidence: number
  source: 'tfidf' | 'groq' | 'none'
  message: string
  result?: number | null
  records: any[]
  records_truncated: boolean
  total_matched: number
  calculation?: string | null
  filters: any
}

export interface RagAskResponse {
  deterministic: AskResponse
  rag_available: boolean
  rag_verified: boolean
  rag_source: 'gemini' | 'groq' | 'tf-idf' | 'none' | null
  rag_answer: string | null
  rag_reason?: string | null
  retrieved: any[]
}

export const askRag = async (question: string): Promise<RagAskResponse> => {
  const { data } = await api.post('/rag-ask', { question })
  return data
}

export const uploadCsv = async (file: File): Promise<{ ok: boolean; rows: number; summary: any }> => {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post('/upload-csv', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return data
}
