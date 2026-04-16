<template>
  <div class="home-page">
    <!-- User Info -->
    <div class="user-info card">
      <div class="user-header">
        <div class="user-avatar">{{ user?.nickname?.charAt(0) || '?' }}</div>
        <div class="user-details">
          <div class="user-name">{{ user?.nickname }}</div>
          <div class="user-level">{{ user?.level }}</div>
        </div>
      </div>
      <div class="user-stats">
        <div class="stat-item">
          <span class="stat-value">{{ user?.total_score || 0 }}</span>
          <span class="stat-label">总分</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ user?.accuracy || 0 }}%</span>
          <span class="stat-label">正确率</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ user?.pk_win_count || 0 }}</span>
          <span class="stat-label">PK胜场</span>
        </div>
      </div>
    </div>

    <!-- Game Modes -->
    <div class="game-modes">
      <h2 class="section-title">选择模式</h2>

      <div class="mode-grid">
        <div class="mode-card card" @click="goToLevelSelect">
          <div class="mode-icon">🏰</div>
          <div class="mode-name">闯关模式</div>
          <div class="mode-desc">7大关卡,难度递增</div>
        </div>

        <div class="mode-card card" @click="startTimedChallenge">
          <div class="mode-icon">⚡</div>
          <div class="mode-name">限时挑战</div>
          <div class="mode-desc">60秒极速答题</div>
        </div>

        <div class="mode-card card" @click="goToCategorySelect">
          <div class="mode-icon">🎲</div>
          <div class="mode-name">随机刷题</div>
          <div class="mode-desc">自由选择分类</div>
        </div>

        <div class="mode-card card" @click="goToPK">
          <div class="mode-icon">⚔️</div>
          <div class="mode-name">PK对战</div>
          <div class="mode-desc">实时双人PK</div>
        </div>
      </div>
    </div>

    <!-- Category Filter -->
    <div class="category-filter">
      <h2 class="section-title">题库分类</h2>
      <div class="category-grid">
        <div
          v-for="cat in categories"
          :key="cat.id"
          class="category-item card"
          @click="startGame('practice', cat.id)"
        >
          <span class="category-icon">{{ cat.icon }}</span>
          <span class="category-name">{{ cat.name }}</span>
        </div>
      </div>
    </div>

    <!-- Bottom Actions -->
    <div class="bottom-actions">
      <button class="btn btn-secondary" @click="goToLeaderboard">
        🏆 排行榜
      </button>
      <button class="btn btn-secondary" @click="goToProfile">
        👤 个人中心
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '@/store'

const router = useRouter()
const store = useGameStore()

const user = ref(store.user)

const categories = [
  { id: 'algo', name: '算法', icon: '🔢' },
  { id: 'network', name: '网络', icon: '🌐' },
  { id: 'os', name: '操作系统', icon: '💻' },
  { id: 'database', name: '数据库', icon: '🗄️' },
  { id: 'frontend', name: '前端', icon: '🎨' },
  { id: 'backend', name: '后端', icon: '⚙️' },
  { id: 'language', name: '编程语言', icon: '📝' }
]

onMounted(async () => {
  const userId = localStorage.getItem('userId')
  if (userId) {
    try {
      user.value = await store.fetchUserStats(parseInt(userId))
    } catch (e) {
      console.error('Failed to fetch user stats')
    }
  }
})

const startGame = async (mode: string, category?: string) => {
  try {
    const count = mode === 'timed' ? 20 : mode === 'level' ? 10 : 5
    await store.fetchQuestions(mode, category, undefined, count)
    router.push(`/game/${mode}`)
  } catch (e) {
    console.error('Failed to start game')
  }
}

const goToLevelSelect = () => {
  router.push('/game/level-select')
}

const startTimedChallenge = async () => {
  await startGame('timed')
}

const goToCategorySelect = () => {
  router.push('/game/category-select')
}

const goToPK = () => {
  router.push('/pk')
}

const goToLeaderboard = () => {
  router.push('/leaderboard')
}

const goToProfile = () => {
  router.push('/profile')
}
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  padding: 1rem;
  padding-bottom: 5rem;
}

.user-info {
  margin-bottom: 1.5rem;
}

.user-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.user-avatar {
  width: 3rem;
  height: 3rem;
  border-radius: 50%;
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  font-weight: 600;
}

.user-name {
  font-size: 1.125rem;
  font-weight: 600;
}

.user-level {
  font-size: 0.875rem;
  color: var(--primary);
}

.user-stats {
  display: flex;
  justify-content: space-around;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--primary);
}

.stat-label {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.section-title {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 0.75rem;
  color: var(--text);
}

.game-modes {
  margin-bottom: 1.5rem;
}

.mode-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.75rem;
}

.mode-card {
  padding: 1rem;
  text-align: center;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.mode-card:hover {
  transform: translateY(-2px);
}

.mode-icon {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.mode-name {
  font-size: 0.875rem;
  font-weight: 600;
  margin-bottom: 0.25rem;
}

.mode-desc {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.category-filter {
  margin-bottom: 1.5rem;
}

.category-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.5rem;
}

.category-item {
  padding: 0.75rem;
  text-align: center;
  cursor: pointer;
}

.category-icon {
  font-size: 1.25rem;
  margin-bottom: 0.25rem;
}

.category-name {
  font-size: 0.75rem;
}

.bottom-actions {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  gap: 0.5rem;
  padding: 1rem;
  background: var(--card-bg);
  box-shadow: 0 -2px 8px var(--shadow);
}

@media screen and (max-width: 768px) {
  .mode-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .category-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>