<script setup lang="ts">
import { ref, onMounted } from 'vue'
import {
  NForm, NFormItem, NInputNumber, NSwitch, NInput, NButton, NSpace, NCard,
  NAlert, NSelect,
} from 'naive-ui'
import { getConfig, updateConfig, type StageAConfig } from '../api/config'

const config = ref<StageAConfig | null>(null)
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const success = ref('')

onMounted(async () => {
  loading.value = true
  try {
    config.value = await getConfig()
  } catch (e: any) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

async function save(persist: boolean) {
  if (!config.value) return
  saving.value = true
  error.value = ''
  success.value = ''
  try {
    config.value = await updateConfig(config.value, persist)
    success.value = persist ? '已保存到配置文件' : '已更新（仅运行时）'
  } catch (e: any) {
    error.value = e.message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <div class="page-container">
    <h2 class="page-title">配置调参</h2>

    <n-alert v-if="error" type="error" closable @close="error = ''" style="margin-bottom: 16px;">
      {{ error }}
    </n-alert>
    <n-alert v-if="success" type="success" closable @close="success = ''" style="margin-bottom: 16px;">
      {{ success }}
    </n-alert>

    <template v-if="config">
      <n-space vertical :size="16">
        <n-card title="归一化 (Normalize)" size="small">
          <n-form label-placement="left" label-width="180">
            <n-form-item label="小写转换">
              <n-switch v-model:value="config.normalize.lowercase" />
            </n-form-item>
            <n-form-item label="全角转半角">
              <n-switch v-model:value="config.normalize.fullwidth_to_halfwidth" />
            </n-form-item>
            <n-form-item label="标点归一">
              <n-switch v-model:value="config.normalize.punctuation_map" />
            </n-form-item>
          </n-form>
        </n-card>

        <n-card title="查询解析 (Query)" size="small">
          <n-form label-placement="left" label-width="180">
            <n-form-item label="启用锚点提取">
              <n-switch v-model:value="config.query.anchors_enabled" />
            </n-form-item>
            <n-form-item label="关键词策略">
              <n-input v-model:value="config.query.keywords_strategy" style="width: 250px;" />
            </n-form-item>
            <n-form-item label="中文 n-gram 最小">
              <n-input-number v-model:value="config.query.zh_ngram_min" :min="1" :max="10" />
            </n-form-item>
            <n-form-item label="中文 n-gram 最大">
              <n-input-number v-model:value="config.query.zh_ngram_max" :min="2" :max="20" />
            </n-form-item>
          </n-form>
        </n-card>

        <n-card title="检索 (Retrieve)" size="small">
          <n-form label-placement="left" label-width="180">
            <n-form-item label="后端">
              <n-select
                v-model:value="config.retrieve.backend"
                :options="[
                  { label: 'Python Scan', value: 'scan' },
                  { label: 'Ripgrep (rg)', value: 'rg' },
                ]"
                style="width: 200px;"
              />
            </n-form-item>
            <n-form-item label="每子查询 TopN">
              <n-input-number v-model:value="config.retrieve.per_subquery_topn" :min="10" :max="10000" />
            </n-form-item>
          </n-form>
        </n-card>

        <n-card title="窗口扩展 (Window)" size="small">
          <n-form label-placement="left" label-width="180">
            <n-form-item label="前后扩展条数">
              <n-input-number v-model:value="config.window.message_k" :min="0" :max="50" />
            </n-form-item>
            <n-form-item label="合并重叠">
              <n-switch v-model:value="config.window.merge_overlaps" />
            </n-form-item>
          </n-form>
        </n-card>

        <n-card title="去重 (Dedupe)" size="small">
          <n-form label-placement="left" label-width="180">
            <n-form-item label="启用去重">
              <n-switch v-model:value="config.dedupe.enabled" />
            </n-form-item>
            <n-form-item label="Jaccard 阈值">
              <n-input-number v-model:value="config.dedupe.jaccard_threshold" :min="0" :max="1" :step="0.05" />
            </n-form-item>
          </n-form>
        </n-card>

        <n-card title="预算控制 (Budget)" size="small">
          <n-form label-placement="left" label-width="180">
            <n-form-item label="最大候选数">
              <n-input-number v-model:value="config.budget.max_candidates" :min="1" :max="200" />
            </n-form-item>
            <n-form-item label="每会话最大块数">
              <n-input-number v-model:value="config.budget.per_conversation_max" :min="1" :max="50" />
            </n-form-item>
            <n-form-item label="优先锚点命中">
              <n-switch v-model:value="config.budget.prefer_anchor_hits" />
            </n-form-item>
          </n-form>
        </n-card>

        <n-space>
          <n-button type="primary" :loading="saving" @click="save(false)">应用（运行时）</n-button>
          <n-button type="warning" :loading="saving" @click="save(true)">保存到文件</n-button>
        </n-space>
      </n-space>
    </template>
  </div>
</template>
