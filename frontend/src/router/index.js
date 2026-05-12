import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/login' },

  // 管理员登录
  { path: '/login', component: () => import('@/views/auth/AdminLogin.vue'), meta: { guest: true } },

  // 家属/老人门户登录
  { path: '/portal-login', component: () => import('@/views/auth/PortalLogin.vue'), meta: { guest: true } },

  // 管理后台
  {
    path: '/admin',
    component: () => import('@/views/admin/AdminLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', component: () => import('@/views/admin/Dashboard.vue') },
      { path: 'residents', component: () => import('@/views/admin/ResidentList.vue') },
      { path: 'residents/new', component: () => import('@/views/admin/ResidentForm.vue') },
      { path: 'nursing', component: () => import('@/views/admin/NursingTasks.vue') },
      { path: 'billing', component: () => import('@/views/admin/BillingManage.vue') },
      { path: 'beds', component: () => import('@/views/admin/BedManage.vue') },
    ],
  },

  // 家属/老人门户
  {
    path: '/portal',
    component: () => import('@/views/portal/PortalLayout.vue'),
    meta: { requiresPortal: true },
    children: [
      { path: '', component: () => import('@/views/portal/PortalHome.vue') },
      { path: 'info', component: () => import('@/views/portal/PersonalInfo.vue') },
      { path: 'ai', component: () => import('@/views/portal/AIQueryZone.vue') },
    ],
  },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(guard => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')
  const isPortal = ['family', 'resident'].includes(role)

  if (guard.meta.requiresAuth && !token) return '/login'
  if (guard.meta.requiresPortal && (!token || !isPortal)) return '/portal-login'
  if (guard.meta.guest && token) return isPortal ? '/portal' : '/admin'
  return true
})

export default router
