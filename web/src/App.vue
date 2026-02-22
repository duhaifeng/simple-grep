<script setup lang="ts">
import { h } from 'vue'
import { useRouter } from 'vue-router'
import { NLayout, NLayoutSider, NLayoutContent, NMenu } from 'naive-ui'
import type { MenuOption } from 'naive-ui'
import { SearchOutline, CloudUploadOutline, SettingsOutline, StatsChartOutline } from '@vicons/ionicons5'
import { NIcon } from 'naive-ui'

const router = useRouter()

function renderIcon(icon: any) {
  return () => h(NIcon, null, { default: () => h(icon) })
}

const menuOptions: MenuOption[] = [
  { label: '搜索', key: 'search', icon: renderIcon(SearchOutline) },
  { label: '数据管理', key: 'data', icon: renderIcon(CloudUploadOutline) },
  { label: '配置调参', key: 'config', icon: renderIcon(SettingsOutline) },
  { label: '评测看板', key: 'eval', icon: renderIcon(StatsChartOutline) },
]

function handleMenuUpdate(key: string) {
  router.push(`/${key}`)
}
</script>

<template>
  <n-layout has-sider style="height: 100vh">
    <n-layout-sider
      bordered
      :width="200"
      :collapsed-width="64"
      show-trigger
      collapse-mode="width"
      content-style="padding: 12px 0;"
    >
      <div style="padding: 16px 20px; font-size: 18px; font-weight: 700; white-space: nowrap;">
        Simple Grep
      </div>
      <n-menu
        :options="menuOptions"
        :default-value="$route.name as string"
        @update:value="handleMenuUpdate"
      />
    </n-layout-sider>
    <n-layout-content content-style="padding: 24px; background: #f5f7fa;">
      <router-view />
    </n-layout-content>
  </n-layout>
</template>
