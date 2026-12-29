import { getToken } from '@/utils/auth'
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  // import.meta.env.BASE_URL是从vite.config.ts中读取系统变量
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/home' },
    {
      path: '/',
      name: 'Layout',
      component: () => import('@/layout/layout.vue'),
      children: [
        { path: 'home', name: 'Home', component: () => import('@/views/home/index.vue') },
        { path: 'lab', name: 'Lab', component: () => import('@/views/lab/index.vue') },
        { path: 'equi', name: 'Equi', component: () => import('@/views/equi/index.vue') },
        { path: 'profile', name: 'Profile', component: () => import('@/views/profile/index.vue') },
        { path: 'lablist', name: 'Lablist', component: () => import('@/views/lablist/index.vue') },
        {
          path: 'lab-equipment',
          name: 'Lab-equipment',
          component: () => import('@/views/labEquiment/index.vue')
        },
        {
          path: 'my-reservation',
          name: 'My-reservation',
          component: () => import('@/views/myReservation/index.vue')
        },
        {
          path: 'password',
          name: 'Password',
          component: () => import('@/views/password/index.vue')
        },
        { path: 'user', name: 'User', component: () => import('@/views/user/index.vue') },
        {
          path: 'audit-reservation',
          name: 'Audit-reservation',
          component: () => import('@/views/auditReservation/index.vue')
        },
        { path: 'ai-chat', name: 'Ai-chat', component: () => import('@/views/aiChat/index.vue') }
      ]
    },
    { path: '/login', name: 'Login', component: () => import('@/views/login/index.vue') },
    { path: '/register', name: 'Register', component: () => import('@/views/register/index.vue') }
  ]
})

//路由守卫：验证当前用户是否携带token
//每次在路由页面跳转之前检查本地是否携带token，如果没有携带token就返回
router.beforeEach((to, from) => {
  //从localStorage中获取当前用户的token
  const token = getToken()
  if (to.path == '/login' || to.path == '/register') {
    //如果是前往登录和注册页面不需要路由守卫
    return true
  } else {
    //携带了token就正常跳转 没有携带token就跳转到登录页面
    return token ? true : '/login'
  }
})

export default router
