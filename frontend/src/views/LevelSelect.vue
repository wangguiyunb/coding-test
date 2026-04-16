<template>
  <div class="level-select-page">
    <div class="header">
      <h1 class="title">闯关模式</h1>
      <p class="subtitle">选择关卡开始挑战</p>
    </div>

    <div class="levels-grid">
      <div
        v-for="(level, index) in levels"
        :key="level.id"
        :class="['level-card', { locked: !isUnlocked(index), current: isCurrentLevel(index) }]"
        @click="selectLevel(level, index)"
      >
        <div class="level-icon">{{ level.icon }}</div>
        <div class="level-info">
          <div class="level-name">{{ level.name }}</div>
          <div class="level-stars">
            <span v-for="star in 3" :key="star" :class="['star', { active: getStars(level.id) >= star }]">
              ⭐
            </span>
          </div>
        </div>
        <div class="level-status">
          <span v-if="isUnlocked(index)" class="status-unlocked">已解锁</span>
          <span v-else class="status-locked">🔒</span>
        </div>
      </div>
    </div>

    <div class="back-button">
      <button class="btn btn-secondary" @click="goBack">返回首页</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '@/store'

const router = useRouter()
const store = useGameStore()

const levels = [
  { id: 'algo', name: '算法基础', icon: '🔢' },
  { id: 'network', name: '计算机网络', icon: '🌐' },
  { id: 'os', name: '操作系统', icon: '💻' },
  { id: 'database', name: '数据库原理', icon: '🗄️' },
  { id: 'frontend', name: '前端开发', icon: '🎨' },
  { id: 'backend', name: '后端架构', icon: '⚙️' },
  { id: 'language', name: '编程语言', icon: '📝' }
]

// Level progress from store (star ratings per category)
const levelProgress = computed(() => store.levelProgress)

// Get stars for a level
const getStars = (levelId: string): number => {
  return levelProgress.value[levelId] || 0
}

// Check if a level is unlocked (first level always unlocked, others need 7+ correct on previous)
const isUnlocked = (index: number): boolean => {
  if (index === 0) return true
  const previousLevelId = levels[index - 1].id
  const previousStars = getStars(previousLevelId)
  // Unlock if previous level has at least 1 star (答对7题以上)
  return previousStars >= 1
}

// Check if this is the current recommended level
const isCurrentLevel = (index: number): boolean => {
  // Find first unlocked level with < 3 stars
  for (let i = 0; i < levels.length; i++) {
    if (isUnlocked(i) && getStars(levels[i].id) < 3) {
      return i === index
    }
  }
  return false
}

// Select a level and start game
const selectLevel = async (level: any, index: number) => {
  if (!isUnlocked(index)) {
    return
  }

  try {
    // Fetch 10 questions for this level (difficulty progression: 4 easy, 3 medium, 3 hard)
    await store.fetchQuestions('level', level.id, undefined, 10)
    router.push(`/game/level/${level.id}`)
  } catch (e) {
    console.error('Failed to start level game')
  }
}

const goBack = () => {
  router.push('/home')
}

onMounted(() => {
  // Load level progress from localStorage
  store.loadLevelProgress()
})
</script>

<style scoped>
.level-select-page {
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

.levels-grid {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  max-width: 500px;
  margin: 0 auto;
}

.level-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: var(--card-bg);
  border-radius: 0.75rem;
  border: 2px solid var(--border);
  cursor: pointer;
  transition: all 0.2s ease;
}

.level-card:hover:not(.locked) {
  border-color: var(--primary);
  transform: translateY(-2px);
}

.level-card.current {
  border-color: var(--primary);
  background: rgba(79, 70, 229, 0.1);
}

.level-card.locked {
  opacity: 0.5;
  cursor: not-allowed;
}

.level-icon {
  font-size: 2rem;
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg);
  border-radius: 0.5rem;
}

.level-info {
  flex: 1;
}

.level-name {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 0.25rem;
}

.level-stars {
  display: flex;
  gap: 0.25rem;
}

.star {
  font-size: 0.875rem;
  opacity: 0.3;
}

.star.active {
  opacity: 1;
}

.level-status {
  font-size: 0.75rem;
}

.status-unlocked {
  color: var(--success);
}

.status-locked {
  font-size: 1.25rem;
}

.back-button {
  margin-top: 1.5rem;
  text-align: center;
}
</style>