import client from './client'

export interface StageAConfig {
  normalize: { lowercase: boolean; fullwidth_to_halfwidth: boolean; punctuation_map: boolean }
  query: { anchors_enabled: boolean; keywords_strategy: string; zh_ngram_min: number; zh_ngram_max: number }
  retrieve: { backend: string; per_subquery_topn: number }
  window: { message_k: number; merge_overlaps: boolean }
  dedupe: { enabled: boolean; jaccard_threshold: number }
  budget: { max_candidates: number; per_conversation_max: number; prefer_anchor_hits: boolean }
}

export async function getConfig(): Promise<StageAConfig> {
  const { data } = await client.get<StageAConfig>('/api/config')
  return data
}

export async function updateConfig(
  body: Partial<StageAConfig>,
  persist = false,
): Promise<StageAConfig> {
  const { data } = await client.put<StageAConfig>('/api/config', body, {
    params: { persist },
  })
  return data
}
