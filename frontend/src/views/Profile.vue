<template>
  <div class="profile-page">
    <div class="profile-container">
      <!-- User Header -->
      <div class="user-header card">
        <div class="user-avatar">{{ user?.nickname?.charAt(0) || '?' }}</div>
        <div class="user-info">
          <div class="user-name">{{ user?.nickname }}</div>
          <div class="user-level">
            <span class="level-icon">{{ getLevelIcon(user?.level_index || 0) }}</span>
            <span class="level-text">{{ user?.level }}</span>
          </div>
        </div>
      </div>

      <!-- Stats Cards -->
      <div class="stats-grid">
        <div class="stat-card card">
          <span class="stat-value">{{ user?.total_score || 0 }}</span>
          <span class="stat-label">总分</span>
        </div>
        <div class="stat-card card">
          <span class="stat-value">{{ user?.correct_count || 0 }}</span>
          <span class="stat-label">正确题数</span>
        </div>
        <div class="stat-card card">
          <span class="stat-value">{{ user?.accuracy || 0 }}%</span>
          <span class="stat-label">正确率</span>
        </div>
        <div class="stat-card card">
          <span class="stat-value">{{ user?.pk_win_count || 0 }}</span>
          <span class="stat-label">PK胜场</span>
        </div>
      </div>

      <!-- Level Progress -->
      <div class="level-progress card">
        <div class="progress-header">
          <span class="current-level">{{ user?.level }}</span>
          <span class="next-level">{{ getNextLevel(user?.level_index || 0) }}</span>
        </div>
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: levelProgress }"></div>
        </div>
        <div class="progress-info">
          <span>{{ user?.total_score || 0 }} 分</span>
          <span>{{ getNextThreshold(user?.level_index || 0) }} 分</span>
        </div>
      </div>

      <!-- Answer History -->
      <div class="history-section">
        <h3 class="section-title">答题历史</h3>
        <div class="history-list">
          <div v-if="answerHistory.length === 0" class="empty-state">
            暂无答题记录
          </div>
          <div
            v-for="record in answerHistory"
            :key="record.question_id"
            :class="['history-item card', record.is_correct ? 'correct' : 'wrong']"
          >
            <div class="item-header">
              <span class="item-category">{{ getCategoryName(record.category) }}</span>
              <span :class="['item-result', record.is_correct ? 'correct' : 'wrong']">
                {{ record.is_correct ? '✓ 正确' : '✗ 错误' }}
              </span>
            </div>
            <div class="item-info">
              <span class="item-difficulty">{{ getDifficultyName(record.difficulty) }}</span>
              <span class="item-score">{{ record.score }}分</span>
            </div>
            <div class="item-time">
              {{ formatTime(record.answered_at) }}
            </div>
          </div>
        </div>
      </div>

      <!-- PK History -->
      <div class="pk-section">
        <h3 class="section-title">PK历史</h3>
        <div class="pk-list">
          <div v-if="pkHistory.length === 0" class="empty-state">
            暂无PK记录
          </div>
          <div
            v-for="record in pkHistory"
            :key="record.session_id"
            :class="['pk-item card', record.result]"
          >
            <div class="pk-header">
              <span :class="['pk-result', record.result]">
                {{ getResultText(record.result) }}
              </span>
              <span class="pk-opponent">vs {{ record.opponent_nickname }}</span>
            </div>
            <div class="pk-scores">
              <span>{{ record.user_score }}</span>
              <span class="pk-vs">:</span>
              <span>{{ record.opponent_score }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Actions -->
      <div class="profile-actions">
        <button class="btn btn-secondary" @click="goBack">
          返回首页
        </button>
        <button class="btn btn-secondary" @click="logout">
          退出登录
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '@/store'
import api from '@/api'

const router = useRouter()
const store = useGameStore()

const user = computed(() => store.user)
const answerHistory = ref<any[]>([])
const pkHistory = ref<any[]>([])

const levelIcons = ['🌱', '🌿', '🌳', '🏠', '🏛️', '👑', '⚡', '🌟']
const levelNames = ['实习生', '初级工程师', '中级工程师', '高级工程师', '架构师', '技术总监', 'VP', 'CTO']
const levelThresholds = [0, 500, 1500, 3000, 5000, 8000, 12000, 20000]

const categoryNames: Record<string, string> = {
  algo: '算法',
  network: '网络',
  os: '操作系统',
  database: '数据库',
  frontend: '前端',
  backend: '后端',
  language: '编程语言'
}

const difficultyNames: Record<string, string> = {
  easy: '简单',
  medium: '中等',
  hard: '困难'
}

const getLevelIcon = (index: number) => levelIcons[index] || '🌱'
const getNextLevel = (index: number) => index < 7 ? levelNames[index + 1] : '最高等级'
const getNextThreshold = (index: number) => index < 7 ? levelThresholds[index + 1] : '∞'
const getCategoryName = (category: string) => categoryNames[category] || category
const getDifficultyName = (difficulty: string) => difficultyNames[difficulty] || difficulty
const getResultText = (result: string) => {
  if (result === 'win') return '胜利'
  if (result === 'lose') return '失败'
  return '平局'
}

const levelProgress = computed(() => {
  if (!user.value) return '0%'
  const score = user.value.total_score
  const currentIndex = user.value.level_index
  if (currentIndex >= 7) return '100%'
  const currentThreshold = levelThresholds[currentIndex]
  const nextThreshold = levelThresholds[currentIndex + 1]
  const progress = ((score - currentThreshold) / (nextThreshold - currentThreshold)) * 100
  return `${Math.min(100, Math.max(0, progress))}%`
})

const formatTime = (timeStr: string) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:${date.getMinutes().toString().padStart(2, '0')}`
}

const fetchHistory = async () => {
  const userId = localStorage.getItem('userId')
  if (!userId) return

  try {
    const answerRes = await api.get(`/answer/history/${userId}?limit=20`) as any
    answerHistory.value = answerRes.records || []

    const pkRes = await api.get(`/pk/history/${userId}?limit=20`) as any
    pkHistory.value = pkRes.records || []
  } catch (e) {
    console.error('Failed to fetch history')
  }
}

const goBack = () => {
  router.push('/home')
}

const logout = () => {
  localStorage.removeItem('userId')
  localStorage.removeItem('nickname')
  router.push('/')
}

onMounted(() => {
  const userId = localStorage.getItem('userId')
  if (userId) {
    store.fetchUserStats(parseInt(userId))
    fetchHistory()
  }
})
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  padding: 1rem;
  background: var(--bg);
}

.profile-container {
  max-width: 600px;
  margin: 0 auto;
}

.user-header {
  padding: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.user-avatar {
  width: 4rem;
  height: 4rem;
  border-radius: 50%;
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.75rem;
  font-weight: 600;
}

.user-name {
  font-size: 1.25rem;
  font-weight: 600;
}

.user-level {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.level-icon {
  font-size: 1rem;
}

.level-text {
  font-size: 0.875rem;
  color: var(--primary);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.stat-card {
  padding: 1rem;
  text-align: center;
}

.stat-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--primary);
}

.stat-label {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.level-progress {
  padding: 1rem;
  margin-bottom: 1rem;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.current-level {
  font-size: 0.875rem;
  font-weight: 500;
}

.next-level {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.progress-bar {
  height: 0.5rem;
  background: var(--border);
  border-radius: 0.25rem;
}

.progress-fill {
  height: 100%;
  background: var(--primary);
  border-radius: 0.25rem;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
}

.history-section,
.pk-section {
  margin-bottom: 1rem;
}

.section-title {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 0.5rem;
}

.history-list,
.pk-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.empty-state {
  text-align: center;
  padding: 2rem;
  color: var(--text-muted);
}

.history-item {
  padding: 0.75rem;
}

.history-item.correct {
  border-left: 3px solid var(--success);
}

.history-item.wrong {
  border-left: 3px solid var(--error);
}

.item-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.25rem;
}

.item-category {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.item-result {
  font-size: 0.75rem;
  font-weight: 500;
}

.item-result.correct {
  color: var(--success);
}

.item-result.wrong {
  color: var(--error);
}

.item-info {
  display: flex;
  gap: 0.5rem;
  font-size: 0.75rem;
}

.item-difficulty {
  color: var(--text-muted);
}

.item-score {
  color: var(--primary);
  font-weight: 500;
}

.item-time {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.pk-item {
  padding: 0.75rem;
}

.pk-item.win {
  border-left: 3px solid var(--success);
}

.pk-item.lose {
  border-left: 3px solid var(--error);
}

.pk-item.draw {
  border-left: 3px solid var(--warning);
}

.pk-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.25rem;
}

.pk-result {
  font-size: 0.875rem;
  font-weight: 500;
}

.pk-result.win {
  color: var(--success);
}

.pk-result.lose {
  color: var(--error);
}

.pk-result.draw {
  color: var(--warning);
}

.pk-opponent {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.pk-scores {
  display: flex;
  justify-content: center;
  gap: 0.5rem;
  font-size: 1rem;
  font-weight: 600;
}

.pk-vs {
  color: var(--text-muted);
}

.profile-actions {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
</style>