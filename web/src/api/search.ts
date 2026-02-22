import client from './client'

export interface Candidate {
  conversation_id: string
  start_message_id: number
  end_message_id: number
  score: number
  matched_terms: string[]
  raw_text_block: string
  meta: Record<string, any>
}

export interface SearchResult {
  query: string
  config_id: string
  elapsed_ms: number
  total_hits: number
  candidates: Candidate[]
  debug: Record<string, any>
}

export interface SearchRequest {
  query: string
  data_file?: string
  config_overrides?: Record<string, any>
}

export async function runSearch(req: SearchRequest): Promise<SearchResult> {
  const { data } = await client.post<SearchResult>('/api/search', req)
  return data
}
