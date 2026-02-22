import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/search' },
    { path: '/search', name: 'search', component: () => import('../views/SearchView.vue') },
    { path: '/data', name: 'data', component: () => import('../views/DataView.vue') },
    { path: '/config', name: 'config', component: () => import('../views/ConfigView.vue') },
    { path: '/eval', name: 'eval', component: () => import('../views/EvalView.vue') },
  ],
})

export default router
