export interface AssetRecord {
  "Asset ID": string
  "Asset": string
  "Centre": string
  "Status": string
  "Value (RM)": number
}
export interface Filters {
  asset: string | null
  centre: string | null
  status: string | null
  asset_id: string | null
}
export interface Deterministic {
  success: boolean
  intent: string
  confidence: number
  source: string
  message: string
  result: number
  records: AssetRecord[]
  records_truncated: boolean
  total_matched: number
  calculation: string
  filters: Filters
}
export interface RagAskResponse {
  deterministic: Deterministic
  rag_available: boolean
  rag_verified: boolean
  rag_source: string
  rag_answer: string | null
  rag_reason: string | null
  retrieved: AssetRecord[]
}
