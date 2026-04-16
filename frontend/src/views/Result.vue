<template>
  <div class="result-page">
    <div class="result-container">
      <!-- Score Display -->
      <div class="score-card card">
        <div class="score-header">
          <span class="score-label">本次得分</span>
          <span class="score-value">{{ totalScore }}</span>
        </div>
        <div class="score-stats">
          <div class="stat-row">
            <span>正确题目</span>
            <span class="stat-highlight">{{ correctCount }}</span>
          </div>
          <div class="stat-row">
            <span>正确率</span>
            <span class="stat-highlight">{{ accuracy }}%</span>
          </div>
          <div class="stat-row">
            <span>题目总数</span>
            <span>{{ results.length }}</span>
          </div>
        </div>
      </div>

      <!-- Level Badge -->
      <div class="level-badge card">
        <div class="level-info">
          <span class="level-icon">{{ getLevelIcon(user?.level_index || 0) }}</span>
          <span class="level-name">{{ user?.level }}</span>
        </div>
        <div class="level-progress">
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: levelProgress }"></div>
          </div>
          <span class="progress-text">{{ user?.total_score || 0 }} 分</span>
        </div>
      </div>

      <!-- Answer Review -->
      <div class="answer-review">
        <h3 class="review-title">答题回顾</h3>
        <div class="review-list">
          <div
            v-for="(result, index) in results"
            :key="index"
            :class="['review-item', result.is_correct ? 'correct' : 'wrong']"
          >
            <div class="review-header">
              <span class="review-number">{{ index + 1 }}</span>
              <span :class="['review-status', result.is_correct ? 'correct' : 'wrong']">
                {{ result.is_correct ? '✓' : '✗' }}
              </span>
            </div>
            <div class="review-question">
              {{ getQuestionContent(result.question_id) }}
            </div>
            <div class="review-detail">
              <span class="your-answer">你的答案: {{ formatAnswer(result.user_answer) }}</span>
              <span v-if="!result.is_correct" class="correct-answer">
                正确答案: {{ formatAnswer(result.correct_answer) }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Actions -->
      <div class="result-actions">
        <button class="btn btn-primary" @click="playAgain">
          继续答题
        </button>
        <button class="btn btn-secondary" @click="goHome">
          返回首页
        </button>
        <button class="btn btn-secondary" @click="shareResult">
          分享结果
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '@/store'
import type { Question } from '@/api'

const router = useRouter()
const store = useGameStore()

const results = computed(() => store.results)
const totalScore = computed(() => store.totalScore)
const correctCount = computed(() => store.correctCount)
const accuracy = computed(() => store.accuracy)
const user = computed(() => store.user)

const questions = ref<Question[]>([])

const levelIcons = ['🌱', '🌿', '🌳', '🏠', '🏛️', '👑', '⚡', '🌟']
const levelThresholds = [0, 500, 1500, 3000, 5000, 8000, 12000, 20000]

const getLevelIcon = (index: number) => levelIcons[index] || '🌱'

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

const getQuestionContent = (questionId: string) => {
  const question = questions.value.find(q => q.id === questionId)
  return question?.content || '题目加载中...'
}

const formatAnswer = (answer: string | string[]) => {
  if (Array.isArray(answer)) {
    return answer.join(', ')
  }
  return answer
}

const playAgain = () => {
  store.resetGame()
  router.push('/home')
}

const goHome = () => {
  store.resetGame()
  router.push('/home')
}

const shareResult = () => {
  generateSharePoster()
}

const generateSharePoster = () => {
  const canvas = document.createElement('canvas')
  canvas.width = 400
  canvas.height = 600
  const ctx = canvas.getContext('2d')

  if (!ctx) return

  // Background gradient
  const gradient = ctx.createLinearGradient(0, 0, canvas.width, canvas.height)
  gradient.addColorStop(0, '#4f46e5')
  gradient.addColorStop(1, '#7c3aed')
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, canvas.width, canvas.height)

  // White card background
  ctx.fillStyle = 'rgba(255, 255, 255, 0.95)'
  ctx.beginPath()
  ctx.moveTo(40, 20)
  ctx.lineTo(canvas.width - 40, 20)
  ctx.quadraticCurveTo(canvas.width - 20, 20, canvas.width - 20, 40)
  ctx.lineTo(canvas.width - 20, canvas.height - 40)
  ctx.quadraticCurveTo(canvas.width - 20, canvas.height - 20, canvas.width - 40, canvas.height - 20)
  ctx.lineTo(40, canvas.height - 20)
  ctx.quadraticCurveTo(20, canvas.height - 20, 20, canvas.height - 40)
  ctx.lineTo(20, 40)
  ctx.quadraticCurveTo(20, 20, 40, 20)
  ctx.closePath()
  ctx.fill()

  // Title
  ctx.fillStyle = '#4f46e5'
  ctx.font = 'bold 24px -apple-system, BlinkMacSystemFont, sans-serif'
  ctx.textAlign = 'center'
  ctx.fillText('答题挑战结果', canvas.width / 2, 70)

  // Score
  ctx.fillStyle = '#1a1a2e'
  ctx.font = 'bold 48px -apple-system, BlinkMacSystemFont, sans-serif'
  ctx.fillText(`${totalScore.value}分`, canvas.width / 2, 140)

  // Level badge
  const levelIcon = getLevelIcon(user.value?.level_index || 0)
  ctx.font = '36px -apple-system, BlinkMacSystemFont, sans-serif'
  ctx.fillText(levelIcon, canvas.width / 2, 200)

  ctx.fillStyle = '#666'
  ctx.font = '16px -apple-system, BlinkMacSystemFont, sans-serif'
  ctx.fillText(user.value?.level || '实习生', canvas.width / 2, 230)

  // Stats
  ctx.fillStyle = '#333'
  ctx.font = '18px -apple-system, BlinkMacSystemFont, sans-serif'
  ctx.textAlign = 'left'

  const statsY = 280
  ctx.fillText(`正确题目: ${correctCount.value}/${results.value.length}`, 60, statsY)
  ctx.fillText(`正确率: ${accuracy.value}%`, 60, statsY + 40)
  ctx.fillText(`累计得分: ${user.value?.total_score || 0}分`, 60, statsY + 80)

  // Result summary bar
  ctx.fillStyle = '#f5f5f5'
  ctx.fillRect(60, statsY + 120, canvas.width - 120, 60)

  const correctPercent = (correctCount.value / results.value.length) * 100
  ctx.fillStyle = '#22c55e'
  ctx.fillRect(60, statsY + 120, (canvas.width - 120) * correctPercent / 100, 60)

  ctx.fillStyle = '#fff'
  ctx.font = 'bold 16px -apple-system, BlinkMacSystemFont, sans-serif'
  ctx.textAlign = 'center'
  ctx.fillText(`${correctPercent.toFixed(0)}% 正确`, canvas.width / 2, statsY + 155)

  // Footer
  ctx.fillStyle = '#999'
  ctx.font = '14px -apple-system, BlinkMacSystemFont, sans-serif'
  ctx.textAlign = 'center'
  ctx.fillText('程序员面试题挑战', canvas.width / 2, canvas.height - 80)
  ctx.fillText(new Date().toLocaleDateString('zh-CN'), canvas.width / 2, canvas.height - 60)

  // Download image
  const link = document.createElement('a')
  link.download = `答题结果_${new Date().toLocaleDateString('zh-CN')}.png`
  link.href = canvas.toDataURL('image/png')
  link.click()
}

onMounted(() => {
  questions.value = store.currentQuestions

  const userId = localStorage.getItem('userId')
  if (userId) {
    store.fetchUserStats(parseInt(userId))
  }
})
</script>

<style scoped>
.result-page {
  min-height: 100vh;
  padding: 1rem;
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
}

.result-container {
  max-width: 500px;
  margin: 0 auto;
}

.score-card {
  text-align: center;
  margin-bottom: 1rem;
}

.score-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.score-label {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.score-value {
  font-size: 2.5rem;
  font-weight: 700;
  color: var(--primary);
}

.score-stats {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 0.25rem 0;
  font-size: 0.875rem;
}

.stat-highlight {
  font-weight: 600;
  color: var(--success);
}

.level-badge {
  margin-bottom: 1rem;
}

.level-info {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
}

.level-icon {
  font-size: 2rem;
}

.level-name {
  font-size: 1.125rem;
  font-weight: 600;
}

.level-progress {
  position: relative;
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

.progress-text {
  display: block;
  text-align: center;
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-top: 0.25rem;
}

.answer-review {
  background: var(--card-bg);
  border-radius: 0.75rem;
  padding: 1rem;
  margin-bottom: 1rem;
}

.review-title {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 0.75rem;
}

.review-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.review-item {
  padding: 0.75rem;
  border-radius: 0.5rem;
  background: var(--bg);
}

.review-item.correct {
  border-left: 3px solid var(--success);
}

.review-item.wrong {
  border-left: 3px solid var(--error);
}

.review-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.25rem;
}

.review-number {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--text-muted);
}

.review-status {
  font-size: 0.875rem;
  font-weight: 600;
}

.review-status.correct {
  color: var(--success);
}

.review-status.wrong {
  color: var(--error);
}

.review-question {
  font-size: 0.875rem;
  line-height: 1.4;
  margin-bottom: 0.25rem;
}

.review-detail {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.your-answer {
  margin-right: 0.5rem;
}

.correct-answer {
  color: var(--success);
}

.result-actions {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.result-actions .btn {
  background: var(--card-bg);
}
</style>