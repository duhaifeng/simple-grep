<script setup lang="ts">
import { computed } from 'vue'
import { NCard, NTag, NSpace, NText } from 'naive-ui'
import type { Candidate } from '../api/search'

const props = defineProps<{ candidate: Candidate }>()

function highlightText(text: string, terms: string[]): string {
  if (!terms.length) return escapeHtml(text)
  const escaped = terms.map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
  const re = new RegExp(`(${escaped.join('|')})`, 'gi')
  return escapeHtml(text).replace(re, '<mark style="background:#ffe58f;padding:0 2px;border-radius:2px;">$1</mark>')
}

function escapeHtml(s: string): string {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
}

const highlightedBlock = computed(() =>
  highlightText(props.candidate.raw_text_block, props.candidate.matched_terms),
)
</script>

<template>
  <n-card size="small" hoverable style="margin-bottom: 12px;">
    <template #header>
      <n-space align="center" :size="8">
        <n-text strong>{{ candidate.conversation_id }}</n-text>
        <n-text depth="3" style="font-size: 12px;">
          msg {{ candidate.start_message_id }}–{{ candidate.end_message_id }}
        </n-text>
        <n-tag type="success" size="small" round>
          Score: {{ candidate.score.toFixed(1) }}
        </n-tag>
      </n-space>
    </template>
    <div style="margin-bottom: 8px;">
      <n-space :size="4">
        <n-tag v-for="t in candidate.matched_terms" :key="t" size="tiny" type="warning">{{ t }}</n-tag>
      </n-space>
    </div>
    <pre
      style="white-space: pre-wrap; word-break: break-all; font-size: 13px; line-height: 1.6; background: #fafafa; padding: 12px; border-radius: 6px; max-height: 300px; overflow-y: auto;"
      v-html="highlightedBlock"
    />
  </n-card>
</template>
