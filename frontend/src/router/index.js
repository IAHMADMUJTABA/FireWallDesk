import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadMe } from '../auth'
const routes = [
  { path: '/', redirect: '/requests' },
  { path: '/login', component: () => import('../views/LoginView.vue') },
  { path: '/register', component: () => import('../views/RegisterView.vue') },
  { path: '/change-password', component: () => import('../views/ChangePasswordView.vue'), meta: { auth: true } },
  { path: '/requests', component: () => import('../views/RequestsView.vue'), meta: { auth: true } },
  { path: '/requests/new', component: () => import('../views/NewRequestView.vue'), meta: { auth: true } },
  { path: '/admin', component: () => import('../views/AdminView.vue'), meta: { auth: true, admin: true } },
]
const router = createRouter({ history: createWebHistory(), routes })
router.beforeEach(async (to) => {
  if (!auth.loaded) await loadMe()
  if (to.meta.auth && !auth.user) return '/login'
  if (to.meta.admin && auth.user?.role !== 'admin') return '/requests'
  if ((to.path === '/login' || to.path === '/register') && auth.user) return '/requests'
})
export default router
