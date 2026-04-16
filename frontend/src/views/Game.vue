<template>
  <div class="game-page">
    <!-- Progress Bar -->
    <div class="progress-bar">
      <div class="progress-fill" :style="{ width: progressWidth }"></div>
      <span class="progress-text">{{ currentIndex + 1 }} / {{ questions.length }}</span>
    </div>

    <!-- Timer (Timed mode only) -->
    <div v-if="gameMode === 'timed'" class="timer">
      <span class="timer-icon">⏱️</span>
      <span class="timer-value">{{ formatTime(timeRemaining) }}</span>
    </div>

    <!-- Combo Counter (Timed mode) -->
    <div v-if="gameMode === 'timed' && comboCount > 0" class="combo-display">
      <span class="combo-icon">🔥</span>
      <span class="combo-count">连对 {{ comboCount }} 题</span>
    </div>

    <!-- Question Card -->
    <div v-if="currentQuestion" class="question-card card">
      <div class="question-header">
        <span class="question-category">{{ getCategoryName(currentQuestion.category) }}</span>
        <span :class="['question-difficulty', currentQuestion.difficulty]">
          {{ getDifficultyName(currentQuestion.difficulty) }}
        </span>
      </div>

      <div class="question-content">
        {{ currentQuestion.content }}
      </div>

      <div class="question-options">
        <div
          v-for="(option, index) in currentQuestion.options"
          :key="index"
          :class="[
            'option-item',
            isSelected(option) ? 'selected' : '',
            showFeedback && isCorrectOption(option) ? 'correct' : '',
            showFeedback && isSelected(option) && !isCorrectOption(option) ? 'wrong' : ''
          ]"
          @click="!showFeedback && selectOption(option)"
        >
          <span class="option-marker">{{ getOptionMarker(index) }}</span>
          <span class="option-text">{{ option }}</span>
        </div>
      </div>

      <!-- Random mode: Show inline feedback after answering -->
      <div v-if="gameMode === 'random' && showFeedback" class="feedback-section">
        <div :class="['feedback-banner', lastAnswerCorrect ? 'correct' : 'wrong']">
          {{ lastAnswerCorrect ? '✓ 正确！' : '✗ 错误' }}
          <span v-if="lastScore > 0">+{{ lastScore }} 分</span>
        </div>
        <div class="explanation-card">
          <div class="correct-answer-display">
            正确答案: {{ formatAnswer(lastCorrectAnswer) }}
          </div>
          <div class="explanation-text">
            {{ lastExplanation }}
          </div>
        </div>
        <button class="btn btn-primary" @click="nextQuestionRandom">
          下一题
        </button>
        <button class="btn btn-secondary" @click="toggleFavorite(currentQuestion.id)">
          {{ isFavorite(currentQuestion.id) ? '★ 已收藏' : '☆ 收藏此题' }}
        </button>
      </div>

      <!-- Submit button (hidden in random mode after feedback) -->
      <button
        v-if="!showFeedback || gameMode !== 'random'"
        class="btn btn-primary w-full mt-3"
        :disabled="!hasSelection"
        @click="submitAnswer"
      >
        确认答案
      </button>
    </div>

    <!-- Loading -->
    <div v-else class="loading-state">
      加载题目中...
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useGameStore } from '@/store'
import type { Question } from '@/api'

const router = useRouter()
const route = useRoute()
const store = useGameStore()

const questions = computed(() => store.currentQuestions)
const currentIndex = computed(() => store.currentIndex)
const currentQuestion = computed(() => store.currentQuestion)

// Determine game mode from route
const gameMode = computed(() => {
  const path = route.path
  if (path.includes('/game/level/')) return 'level'
  if (path.includes('/game/random')) return 'random'
  if (path.includes('/game/timed')) return 'timed'
  return route.params.mode as string || 'practice'
})

const selectedOptions = ref<string[]>([])
const timeRemaining = ref(60)
const comboCount = computed(() => store.comboCount)
let timerInterval: number | null = null

// Feedback state for random mode
const showFeedback = ref(false)
const lastAnswerCorrect = ref(false)
const lastScore = ref(0)
const lastCorrectAnswer = ref<string | string[]>('')
const lastExplanation = ref('')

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

const progressWidth = computed(() => {
  if (questions.value.length === 0) return '0%'
  return `${((currentIndex.value + 1) / questions.value.length) * 100}%`
})

const hasSelection = computed(() => selectedOptions.value.length > 0)

const isSelected = (option: string) => selectedOptions.value.includes(option)

const isCorrectOption = (option: string) => {
  if (!currentQuestion.value || !showFeedback.value) return false
  const answer = currentQuestion.value.answer
  if (currentQuestion.value.type === 'multi') {
    return Array.isArray(answer) && answer.includes(getOptionMarker(currentQuestion.value.options.indexOf(option)))
  }
  return getOptionMarker(currentQuestion.value.options.indexOf(option)) === answer
}

const getCategoryName = (category: string) => categoryNames[category] || category
const getDifficultyName = (difficulty: string) => difficultyNames[difficulty] || difficulty
const getOptionMarker = (index: number) => ['A', 'B', 'C', 'D', 'E', 'F'][index]

const formatAnswer = (answer: string | string[]) => {
  if (Array.isArray(answer)) return answer.join(', ')
  return answer
}

const selectOption = (option: string) => {
  if (!currentQuestion.value) return

  if (currentQuestion.value.type === 'multi') {
    const index = selectedOptions.value.indexOf(option)
    if (index >= 0) {
      selectedOptions.value.splice(index, 1)
    } else {
      selectedOptions.value.push(option)
    }
  } else {
    selectedOptions.value = [option]
  }
}

const submitAnswer = async () => {
  if (!currentQuestion.value || selectedOptions.value.length === 0) return

  const questionType = currentQuestion.value.type
  let answer: string | string[]

  if (questionType === 'multi') {
    answer = selectedOptions.value.map(opt => {
      const index = currentQuestion.value!.options.indexOf(opt)
      return getOptionMarker(index)
    })
  } else {
    const index = currentQuestion.value.options.indexOf(selectedOptions.value[0])
    answer = getOptionMarker(index)
  }

  try {
    const result = await store.submitAnswer(
      currentQuestion.value.id,
      answer,
      gameMode.value === 'timed' ? comboCount.value : undefined,
      gameMode.value === 'timed' ? timeRemaining.value : undefined
    )

    if (gameMode.value === 'random') {
      showFeedback.value = true
      lastAnswerCorrect.value = result.is_correct
      lastScore.value = result.score
      lastCorrectAnswer.value = result.correct_answer
      lastExplanation.value = result.explanation
    } else if (gameMode.value === 'timed') {
      if (result.is_correct) {
        timeRemaining.value += 3
      }
      selectedOptions.value = []
      if (!store.nextQuestion()) {
        router.push('/result')
      }
    } else {
      selectedOptions.value = []
      if (!store.nextQuestion()) {
        const correctCount = store.results.filter(r => r.is_correct).length
        const stars = correctCount >= 10 ? 3 : correctCount >= 8 ? 2 : correctCount >= 7 ? 1 : 0
        if (stars > 0) {
          const category = route.params.category as string
          if (category) {
            store.saveLevelProgress(category, Math.max(store.levelProgress[category] || 0, stars))
          }
        }
        router.push('/result')
      }
    }
  } catch (e) {
    console.error('Failed to submit answer')
  }
}

const nextQuestionRandom = () => {
  showFeedback.value = false
  selectedOptions.value = []
  if (!store.nextQuestion()) {
    router.push('/result')
  }
}

const toggleFavorite = (questionId: string) => {
  store.toggleFavorite(questionId)
}

const isFavorite = (questionId: string) => store.isFavorite(questionId)

const formatTime = (seconds: number) => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

const startTimer = () => {
  if (gameMode.value === 'timed') {
    timeRemaining.value = 60
    timerInterval = setInterval(() => {
      timeRemaining.value--
      if (timeRemaining.value <= 0) {
        clearInterval(timerInterval!)
        router.push('/result')
      }
    }, 1000)
  }
}

watch(currentQuestion, () => {
  selectedOptions.value = []
  showFeedback.value = false
})

onMounted(() => {
  startTimer()
  store.loadFavorites()
})

onUnmounted(() => {
  if (timerInterval) clearInterval(timerInterval)
})
</script>

<style scoped>
.game-page {
  min-height: 100vh;
  padding: 1rem;
  background: var(--bg);
}

.progress-bar {
  position: relative;
  height: 2rem;
  background: var(--border);
  border-radius: 0.5rem;
  margin-bottom: 1rem;
}

.progress-fill {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  background: var(--primary);
  border-radius: 0.5rem;
  transition: width 0.3s ease;
}

.progress-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 0.875rem;
  font-weight: 500;
  color: white;
}

.timer {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.5rem;
  background: var(--card-bg);
  border-radius: 0.5rem;
  margin-bottom: 1rem;
}

.timer-icon {
  font-size: 1.25rem;
}

.timer-value {
  font-size: 1rem;
  font-weight: 600;
  color: var(--primary);
}

.combo-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.5rem;
  background: rgba(245, 158, 11, 0.1);
  border-radius: 0.5rem;
  margin-bottom: 1rem;
}

.combo-icon {
  font-size: 1rem;
}

.combo-count {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--warning);
}

.question-card {
  padding: 1.5rem;
}

.question-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 1rem;
}

.question-category {
  font-size: 0.75rem;
  color: var(--text-muted);
  padding: 0.25rem 0.5rem;
  background: var(--bg);
  border-radius: 0.25rem;
}

.question-difficulty {
  font-size: 0.75rem;
  font-weight: 500;
  padding: 0.25rem 0.5rem;
  border-radius: 0.25rem;
}

.question-difficulty.easy {
  background: rgba(34, 197, 94, 0.1);
  color: var(--success);
}

.question-difficulty.medium {
  background: rgba(245, 158, 11, 0.1);
  color: var(--warning);
}

.question-difficulty.hard {
  background: rgba(239, 68, 68, 0.1);
  color: var(--error);
}

.question-content {
  font-size: 1rem;
  line-height: 1.5;
  margin-bottom: 1.5rem;
}

.question-options {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  background: var(--bg);
  border: 2px solid var(--border);
  border-radius: 0.5rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.option-item:hover:not(.correct):not(.wrong) {
  border-color: var(--primary);
}

.option-item.selected {
  border-color: var(--primary);
  background: rgba(79, 70, 229, 0.1);
}

.option-item.correct {
  border-color: var(--success);
  background: rgba(34, 197, 94, 0.1);
}

.option-item.wrong {
  border-color: var(--error);
  background: rgba(239, 68, 68, 0.1);
}

.option-marker {
  width: 1.5rem;
  height: 1.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text);
  border-radius: 50%;
  background: var(--card-bg);
}

.option-item.selected .option-marker {
  background: var(--primary);
  color: white;
}

.option-item.correct .option-marker {
  background: var(--success);
  color: white;
}

.option-item.wrong .option-marker {
  background: var(--error);
  color: white;
}

.option-text {
  font-size: 0.9375rem;
}

.feedback-section {
  margin-top: 1rem;
}

.feedback-banner {
  padding: 0.75rem;
  border-radius: 0.5rem;
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 0.75rem;
}

.feedback-banner.correct {
  background: rgba(34, 197, 94, 0.1);
  color: var(--success);
}

.feedback-banner.wrong {
  background: rgba(239, 68, 68, 0.1);
  color: var(--error);
}

.explanation-card {
  padding: 1rem;
  background: var(--bg);
  border-radius: 0.5rem;
  margin-bottom: 1rem;
}

.correct-answer-display {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--success);
  margin-bottom: 0.5rem;
}

.explanation-text {
  font-size: 0.875rem;
  line-height: 1.4;
  color: var(--text-muted);
}

.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 50vh;
  color: var(--text-muted);
}
</style>