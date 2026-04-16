<template>
  <div class="category-select-page">
    <div class="header">
      <h1 class="title">随机刷题</h1>
      <p class="subtitle">选择感兴趣的分类开始练习</p>
    </div>

    <div class="categories-grid">
      <div
        v-for="cat in categories"
        :key="cat.id"
        class="category-card card"
        @click="selectCategory(cat.id)"
      >
        <div class="category-icon">{{ cat.icon }}</div>
        <div class="category-name">{{ cat.name }}</div>
        <div class="category-count">{{ getQuestionCount(cat.id) }}题</div>
      </div>
    </div>

    <div class="all-categories">
      <button class="btn btn-primary w-full" @click="selectAllCategories">
        全部分类随机刷题
      </button>
    </div>

    <div class="back-button">
      <button class="btn btn-secondary" @click="goBack">返回首页</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '@/store'

const router = useRouter()
const store = useGameStore()

const categories = [
  { id: 'algo', name: '算法', icon: '🔢' },
  { id: 'network', name: '网络', icon: '🌐' },
  { id: 'os', name: '操作系统', icon: '💻' },
  { id: 'database', name: '数据库', icon: '🗄️' },
  { id: 'frontend', name: '前端', icon: '🎨' },
  { id: 'backend', name: '后端', icon: '⚙️' },
  { id: 'language', name: '编程语言', icon: '📝' }
]

// Question count per category (approximate from data)
const questionCounts: Record<string, number> = {
  algo: 30,
  network: 30,
  os: 30,
  database: 30,
  frontend: 30,
  backend: 30,
  language: 30
}

const getQuestionCount = (categoryId: string): number => {
  return questionCounts[categoryId] || 30
}

const selectCategory = async (categoryId: string) => {
  try {
    await store.fetchQuestions('random', categoryId, undefined, 10)
    router.push(`/game/random/${categoryId}`)
  } catch (e) {
    console.error('Failed to start random game')
  }
}

const selectAllCategories = async () => {
  try {
    await store.fetchQuestions('random', undefined, undefined, 10)
    router.push('/game/random')
  } catch (e) {
    console.error('Failed to start random game')
  }
}

const goBack = () => {
  router.push('/home')
}

onMounted(() => {
  // Could fetch actual question counts from API
})
</script>

<style scoped>
.category-select-page {
  min-height: 100vh;
  padding: 1rem;
  background: var(--bg);
}

.header {
  text-align: center;
  margin-bottom: 1.5rem;
}

.title {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text);
}

.subtitle {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.75rem;
  max-width: 500px;
  margin: 0 auto 1rem;
}

.category-card {
  padding: 1rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.category-card:hover {
  border-color: var(--primary);
  transform: translateY(-2px);
}

.category-icon {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.category-name {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 0.25rem;
}

.category-count {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.all-categories {
  max-width: 500px;
  margin: 0 auto;
}

.back-button {
  margin-top: 1.5rem;
  text-align: center;
}
</style>