import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Search', component: () => import('../views/SearchView.vue') },
  { path: '/library', name: 'Library', component: () => import('../views/LibraryView.vue') },
  { path: '/compare/:queryId/:matchId', name: 'Compare', component: () => import('../views/CompareView.vue') },
  { path: '/dashboard', name: 'Dashboard', component: () => import('../views/DashboardView.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
