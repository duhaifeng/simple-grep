<script setup lang="ts">
import { ref, onMounted } from 'vue'
import {
  NButton, NInput, NSelect, NSpace, NCard, NDataTable, NAlert, NStatistic,
  NModal, NScrollbar, NSpin,
} from 'naive-ui'
import { listFiles, type FileInfo } from '../api/data'
import { runEval, listEvalResults, getEvalResult, type EvalResultSummary, type EvalResultDetail } from '../api/eval'

const files = ref<FileInfo[]>([])
const goldFile = ref('')
const dataFile = ref<string | null>(null)
const evalName = ref('')
const loading = ref(false)
const error = ref('')
const results = ref<EvalResultSummary[]>([])
const detailVisible = ref(false)
const detailData = ref<EvalResultDetail | null>(null)

onMounted(async () => {
  try {
    files.value = await listFiles()
    results.value = await listEvalResults()
  } catch { /* ignore */ }
})

const fileOptions = ref<any[]>([])
import { watch } from 'vue'
watch(files, (f) => {
  fileOptions.value = f.map((fi) => ({ label: fi.path, value: fi.path }))
}, { immediate: true })

async function doRun() {
  if (!goldFile.value || !dataFile.value) return
  loading.value = true
  error.value = ''
  try {
    await runEval({
      gold_file: goldFile.value,
      data_file: dataFile.value,
      name: evalName.value || undefined,
    })
    results.value = await listEvalResults()
  } catch (e: any) {
    error.value = e.response?.data?.detail || e.message
  } finally {
    loading.value = false
  }
}

async function showDetail(evalId: string) {
  try {
    detailData.value = await getEvalResult(evalId)
    detailVisible.value = true
  } catch (e: any) {
    error.value = e.message
  }
}

const resultColumns = [
  { title: 'ID', key: 'eval_id', width: 240 },
  { title: '名称', key: 'name', width: 120 },
  { title: 'Recall@10', key: 'r10', width: 100, render: (r: EvalResultSummary) => r.metrics_summary.recall_at_10?.toFixed(4) || '-' },
  { title: '创建时间', key: 'created_at', width: 180 },
  {
    title: '操作',
    key: 'actions',
    width: 80,
    render: (r: EvalResultSummary) => ({
      component: NButton,
      props: { size: 'small', onClick: () => showDetail(r.eval_id) },
      children: '详情',
    }),
  },
]
</script>

<template>
  <div class="page-container">
    <h2 class="page-title">评测看板</h2>

    <n-space vertical :size="16">
      <n-card title="运行评测" size="small">
        <n-space vertical :size="12">
          <n-input v-model:value="goldFile" placeholder="Gold 标注文件路径（如 eval/datasets/gold.jsonl）" />
          <n-select v-model:value="dataFile" :options="fileOptions" placeholder="选择数据文件" clearable />
          <n-input v-model:value="evalName" placeholder="评测名称标签（可选）" />
          <n-button type="primary" :loading="loading" @click="doRun">运行</n-button>
        </n-space>
      </n-card>

      <n-alert v-if="error" type="error" closable @close="error = ''">{{ error }}</n-alert>

      <n-card title="历史评测" size="small">
        <n-data-table :columns="resultColumns" :data="results" bordered size="small" />
      </n-card>

      <n-modal v-model:show="detailVisible" preset="card" title="评测详情" style="width: 900px;">
        <template v-if="detailData">
          <n-space :size="24" style="margin-bottom: 16px;">
            <n-statistic label="Recall@5" :value="detailData.metrics.recall_at_5" />
            <n-statistic label="Recall@10" :value="detailData.metrics.recall_at_10" />
            <n-statistic label="Recall@20" :value="detailData.metrics.recall_at_20" />
            <n-statistic label="平均耗时(ms)" :value="detailData.metrics.avg_latency_ms" />
            <n-statistic label="平均候选数" :value="detailData.metrics.avg_candidates" />
          </n-space>
          <n-scrollbar style="max-height: 400px;">
            <pre style="font-size: 12px;">{{ JSON.stringify(detailData.per_query, null, 2) }}</pre>
          </n-scrollbar>
        </template>
      </n-modal>
    </n-space>
  </div>
</template>
