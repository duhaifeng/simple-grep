<script setup lang="ts">
import { ref, watch } from 'vue'
import {
  NButton, NUpload, NDataTable, NSpace, NAlert, NModal, NText, NScrollbar,
} from 'naive-ui'
import type { UploadFileInfo } from 'naive-ui'
import { listFiles, uploadFile, previewFile, type FileInfo } from '../api/data'

const files = ref<FileInfo[]>([])
const loading = ref(false)
const error = ref('')
const previewVisible = ref(false)
const previewMessages = ref<Record<string, any>[]>([])
const previewFileName = ref('')

async function loadFiles() {
  loading.value = true
  try {
    files.value = await listFiles()
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
loadFiles()

const columns = [
  { title: '文件路径', key: 'path' },
  { title: '消息数', key: 'message_count', width: 100 },
  {
    title: '大小',
    key: 'size_bytes',
    width: 100,
    render: (row: FileInfo) => `${(row.size_bytes / 1024).toFixed(1)} KB`,
  },
  { title: '修改时间', key: 'modified_at', width: 180 },
  {
    title: '操作',
    key: 'actions',
    width: 80,
    render: (row: FileInfo) => {
      return {
        component: NButton,
        props: {
          size: 'small',
          onClick: () => showPreview(row.path),
        },
        children: '预览',
      }
    },
  },
]

async function showPreview(filePath: string) {
  previewFileName.value = filePath
  try {
    const res = await previewFile(filePath, 30)
    previewMessages.value = res.messages
    previewVisible.value = true
  } catch (e: any) {
    error.value = e.message
  }
}

async function handleUpload({ file }: { file: UploadFileInfo }) {
  if (!file.file) return
  try {
    await uploadFile(file.file)
    await loadFiles()
  } catch (e: any) {
    error.value = e.response?.data?.detail || e.message
  }
}
</script>

<template>
  <div class="page-container">
    <h2 class="page-title">数据管理</h2>

    <n-space vertical :size="16">
      <n-upload
        :custom-request="({ file }) => handleUpload({ file })"
        accept=".jsonl"
        :show-file-list="false"
      >
        <n-button type="primary">上传 JSONL 文件</n-button>
      </n-upload>

      <n-alert v-if="error" type="error" closable @close="error = ''">{{ error }}</n-alert>

      <n-data-table :columns="columns" :data="files" :loading="loading" bordered />

      <n-modal v-model:show="previewVisible" preset="card" :title="`预览: ${previewFileName}`" style="width: 800px;">
        <n-scrollbar style="max-height: 500px;">
          <pre style="font-size: 12px; line-height: 1.5;">{{ JSON.stringify(previewMessages, null, 2) }}</pre>
        </n-scrollbar>
      </n-modal>
    </n-space>
  </div>
</template>
