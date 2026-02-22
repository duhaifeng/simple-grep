import client from './client'

export interface EvalRunRequest {
  gold_file: string
  data_file: string
  config_overrides?: Record<string, any>
  name?: string
}

export interface EvalMetrics {
  recall_at_5: number
  recall_at_10: number
  recall_at_20: number
  avg_latency_ms: number
  avg_candidates: number
}

export interface EvalResultSummary {
  eval_id: string
  name?: string
  created_at: string
  metrics_summary: EvalMetrics
}

export interface EvalResultDetail {
  eval_id: string
  status: string
  created_at: string
  metrics: EvalMetrics
  per_query: Record<string, any>[]
}

export async function runEval(req: EvalRunRequest): Promise<EvalResultDetail> {
  const { data } = await client.post<EvalResultDetail>('/api/eval/run', req)
  return data
}

export async function listEvalResults(): Promise<EvalResultSummary[]> {
  const { data } = await client.get<{ results: EvalResultSummary[] }>('/api/eval/results')
  return data.results
}

export async function getEvalResult(evalId: string): Promise<EvalResultDetail> {
  const { data } = await client.get<EvalResultDetail>(`/api/eval/results/${evalId}`)
  return data
}
