import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue')
  },
  {
    path: '/extraction',
    name: 'Extraction',
    component: () => import('@/views/Extraction.vue')
  },
  {
    path: '/cleaning',
    name: 'Cleaning',
    component: () => import('@/views/Cleaning.vue')
  },
  {
    path: '/technologies',
    name: 'Technologies',
    component: () => import('@/views/Technologies.vue')
  },
  {
    path: '/trends',
    name: 'Trends',
    component: () => import('@/views/Trends.vue')
  },
  {
    path: '/traceability',
    name: 'Traceability',
    component: () => import('@/views/Traceability.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
