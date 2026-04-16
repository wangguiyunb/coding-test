import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/home',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/game/level-select',
    name: 'LevelSelect',
    component: () => import('@/views/LevelSelect.vue'),
    meta: { title: '闯关选择' }
  },
  {
    path: '/game/category-select',
    name: 'CategorySelect',
    component: () => import('@/views/CategorySelect.vue'),
    meta: { title: '分类选择' }
  },
  {
    path: '/game/level/:category',
    name: 'GameLevel',
    component: () => import('@/views/Game.vue'),
    meta: { title: '闯关答题' }
  },
  {
    path: '/game/random/:category?',
    name: 'GameRandom',
    component: () => import('@/views/Game.vue'),
    meta: { title: '随机刷题' }
  },
  {
    path: '/game/timed',
    name: 'GameTimed',
    component: () => import('@/views/Game.vue'),
    meta: { title: '限时挑战' }
  },
  {
    path: '/game/:mode',
    name: 'Game',
    component: () => import('@/views/Game.vue'),
    meta: { title: '答题' }
  },
  {
    path: '/pk',
    name: 'PK',
    component: () => import('@/views/PK.vue'),
    meta: { title: 'PK对战' }
  },
  {
    path: '/leaderboard',
    name: 'Leaderboard',
    component: () => import('@/views/Leaderboard.vue'),
    meta: { title: '排行榜' }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { title: '个人中心' }
  },
  {
    path: '/result',
    name: 'Result',
    component: () => import('@/views/Result.vue'),
    meta: { title: '答题结果' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard to check if user is logged in
router.beforeEach((to, from, next) => {
  const userId = localStorage.getItem('userId')

  // If going to login page, always allow
  if (to.path === '/') {
    next()
    return
  }

  // If not logged in and trying to access other pages, redirect to login
  if (!userId) {
    next('/')
    return
  }

  next()
})

export default router