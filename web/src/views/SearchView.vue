<script setup lang="ts">
import { ref } from 'vue'
import {
  NInput, NButton, NSelect, NSpin, NSpace, NAlert, NText, NStatistic,
} from 'naive-ui'
import { runSearch, type SearchResult } from '../api/search'
import { listFiles, type FileInfo } from '../api/data'
import CandidateCard from '../components/CandidateCard.vue'

const query = ref('')
const selectedFile = ref<string | null>(null)
const files = ref<FileInfo[]>([])
const loading = ref(false)
const result = ref<SearchResult | null>(null)
const error = ref('')

async function loadFiles() {
  try {
    files.value = await listFiles()
    if (files.value.length && !selectedFile.value) {
      selectedFile.value = files.value[0].path
    }
  } catch { /* ignore */ }
}
loadFiles()

const fileOptions = ref<any[]>([])
import { watch } from 'vue'
watch(files, (f) => {
  fileOptions.value = f.map((fi) => ({ label: `${fi.path} (${fi.message_count} msgs)`, value: fi.path }))
}, { immediate: true })

async function doSearch() {
  if (!query.value.trim()) return
  loading.value = true
  error.value = ''
  result.value = null
  try {
    result.value = await runSearch({
      query: query.value,
      data_file: selectedFile.value || undefined,
    })
  } catch (e: any) {
    error.value = e.response?.data?.detail || e.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="page-container">
    <h2 class="page-title">搜索</h2>

    <n-space vertical :size="16">
      <n-select
        v-model:value="selectedFile"
        :options="fileOptions"
        placeholder="选择数据文件"
        clearable
        style="max-width: 500px;"
      />

      <n-space>
        <n-input
          v-model:value="query"
          placeholder="输入查询（如：订单号12345为什么退款）"
          style="width: 500px;"
          @keyup.enter="doSearch"
        />
        <n-button type="primary" :loading="loading" @click="doSearch">搜索</n-button>
      </n-space>

      <n-alert v-if="error" type="error" closable @close="error = ''">{{ error }}</n-alert>

      <n-spin :show="loading">
        <template v-if="result">
          <n-space :size="24" style="margin-bottom: 16px;">
            <n-statistic label="候选数" :value="result.candidates.length" />
            <n-statistic label="总命中" :value="result.total_hits" />
            <n-statistic label="耗时(ms)" :value="result.elapsed_ms" />
          </n-space>

          <div v-if="result.debug" style="margin-bottom: 16px; font-size: 12px; color: #999;">
            锚点: {{ result.debug.parsed_anchors?.join(', ') || '无' }} |
            关键词: {{ result.debug.parsed_keywords?.join(', ') || '无' }}
          </div>

          <candidate-card
            v-for="(c, i) in result.candidates"
            :key="i"
            :candidate="c"
          />

          <n-text v-if="!result.candidates.length" depth="3">无召回结果</n-text>
        </template>
      </n-spin>
    </n-space>
  </div>
</template>
