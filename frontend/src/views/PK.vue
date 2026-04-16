<template>
  <div class="pk-page">
    <!-- Phase 1: Room Selection -->
    <div v-if="pkPhase === 'selection'" class="selection-phase">
      <div class="header">
        <h1 class="title">PK对战</h1>
        <p class="subtitle">实时双人答题挑战</p>
      </div>

      <div class="action-buttons">
        <button class="btn btn-primary w-full" @click="createRoom">
          创建房间
        </button>

        <div class="join-section">
          <input
            v-model="joinRoomId"
            type="text"
            class="input"
            placeholder="输入房间号"
            maxlength="6"
          />
          <button class="btn btn-secondary" @click="joinRoom" :disabled="!joinRoomId">
            加入房间
          </button>
        </div>
      </div>

      <div class="back-button">
        <button class="btn btn-secondary" @click="goHome">返回首页</button>
      </div>
    </div>

    <!-- Phase 2: Waiting Room -->
    <div v-if="pkPhase === 'waiting'" class="waiting-phase">
      <div class="room-info card">
        <div class="room-id-display">
          <span class="label">房间号</span>
          <span class="room-code">{{ roomId }}</span>
          <button class="btn btn-sm" @click="copyRoomId">复制</button>
        </div>

        <div class="waiting-status">
          <div class="spinner"></div>
          <span>等待对手加入...</span>
        </div>

        <div class="players-preview">
          <div class="player-slot">
            <div class="player-avatar">{{ user?.nickname?.charAt(0) }}</div>
            <span class="player-name">{{ user?.nickname }}</span>
          </div>
          <div class="player-slot empty">
            <div class="player-avatar">?</div>
            <span class="player-name">等待中...</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Phase 3: PK Battle -->
    <div v-if="pkPhase === 'battle'" class="battle-phase">
      <!-- Players & Scores -->
      <div class="battle-header">
        <div class="player-card">
          <div class="player-avatar me">{{ user?.nickname?.charAt(0) }}</div>
          <span class="player-name">{{ user?.nickname }}</span>
          <span class="player-score">{{ myScore }}</span>
        </div>
        <div class="vs-divider">VS</div>
        <div class="player-card">
          <div class="player-avatar opponent">{{ opponent?.nickname?.charAt(0) }}</div>
          <span class="player-name">{{ opponent?.nickname }}</span>
          <span class="player-score">{{ opponentScore }}</span>
        </div>
      </div>

      <!-- Progress Points -->
      <div class="progress-points">
        <span
          v-for="i in 10"
          :key="i"
          :class="[
            'progress-point',
            i <= currentQuestionIndex ? 'answered' : '',
            i === currentQuestionIndex + 1 ? 'current' : ''
          ]"
        >{{ i }}</span>
      </div>

      <!-- Timer -->
      <div v-if="currentQuestion" class="timer-bar">
        <div class="timer-fill" :style="{ width: timerProgress }"></div>
        <span class="timer-text">{{ timeRemaining }}秒</span>
      </div>

      <!-- Question -->
      <div v-if="currentQuestion" class="question-card card">
        <div class="question-header">
          <span class="question-number">第 {{ currentQuestionIndex + 1 }} 题</span>
          <span :class="['question-difficulty', currentQuestion.difficulty]">
            {{ getDifficultyName(currentQuestion.difficulty) }}
          </span>
        </div>

        <div class="question-content">{{ currentQuestion.content }}</div>

        <div class="question-options">
          <div
            v-for="(option, index) in currentQuestion.options"
            :key="index"
            :class="['option-item', selectedOption === option ? 'selected' : '']"
            @click="selectOption(option)"
          >
            <span class="option-marker">{{ getOptionMarker(index) }}</span>
            <span class="option-text">{{ option }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Phase 4: Result -->
    <div v-if="pkPhase === 'result'" class="result-phase">
      <div class="result-card card">
        <div :class="['result-animation', resultType]">
          {{ resultText }}
        </div>

        <div class="result-stats">
          <div class="stat-row">
            <span class="stat-label">我的得分</span>
            <span class="stat-value">{{ myScore }}</span>
          </div>
          <div class="stat-row">
            <span class="stat-label">对手得分</span>
            <span class="stat-value">{{ opponentScore }}</span>
          </div>
          <div class="stat-row">
            <span class="stat-label">答对题数</span>
            <span class="stat-value">{{ myCorrectCount }} / 10</span>
          </div>
        </div>

        <div class="result-actions">
          <button class="btn btn-primary" @click="startNewPK">再来一局</button>
          <button class="btn btn-secondary" @click="goHome">返回首页</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '@/store'
import api from '@/api'
import { WebSocketClient, type PKMessage } from '@/api/ws'

const router = useRouter()
const store = useGameStore()

const pkPhase = ref<'selection' | 'waiting' | 'battle' | 'result'>('selection')
const roomId = ref('')
const joinRoomId = ref('')
const user = computed(() => store.user)
const opponent = ref<any>(null)
const myScore = ref(0)
const opponentScore = ref(0)
const currentQuestionIndex = ref(0)
const currentQuestion = ref<any>(null)
const questions = ref<any[]>([])
const selectedOption = ref('')
const timeRemaining = ref(15)
const myCorrectCount = ref(0)

const resultType = ref<'win' | 'lose' | 'draw'>('draw')
const resultText = computed(() => {
  if (resultType.value === 'win') return '🎉 获胜！'
  if (resultType.value === 'lose') return '😢 失败'
  return '🤝 平局'
})

const timerProgress = computed(() => `${(timeRemaining.value / 15) * 100}%`)

let wsClient: WebSocketClient | null = null
let timerInterval: number | null = null

const difficultyNames: Record<string, string> = { easy: '简单', medium: '中等', hard: '困难' }
const getDifficultyName = (d: string) => difficultyNames[d] || d
const getOptionMarker = (i: number) => ['A', 'B', 'C', 'D', 'E', 'F'][i]

const createRoom = async () => {
  const userId = localStorage.getItem('userId')
  if (!userId) return

  try {
    const res = await api.post('/pk/create', { user_id: parseInt(userId) }) as any
    roomId.value = res.room_id
    pkPhase.value = 'waiting'
    connectWebSocket(roomId.value, parseInt(userId))
  } catch (e) {
    console.error('Failed to create room')
  }
}

const joinRoom = async () => {
  const userId = localStorage.getItem('userId')
  if (!userId || !joinRoomId.value) return

  try {
    const res = await api.post('/pk/join', {
      room_id: joinRoomId.value.toUpperCase(),
      user_id: parseInt(userId)
    }) as any
    roomId.value = joinRoomId.value.toUpperCase()
    pkPhase.value = 'waiting'
    connectWebSocket(roomId.value, parseInt(userId))

    // Fetch opponent info
    const roomInfo = await api.get(`/pk/room/${roomId.value}`) as any
    if (roomInfo.user2?.id !== parseInt(userId)) {
      opponent.value = roomInfo.user1
    } else {
      opponent.value = roomInfo.user2
    }
  } catch (e) {
    console.error('Failed to join room')
  }
}

const connectWebSocket = (room: string, userId: number) => {
  wsClient = new WebSocketClient()
  wsClient.connect(room, userId)
  wsClient.onMessage(handleWSMessage)
}

const handleWSMessage = (data: PKMessage) => {
  switch (data.type) {
    case 'waiting':
      break

    case 'start':
      questions.value = data.questions || []
      pkPhase.value = 'battle'
      currentQuestionIndex.value = 0
      currentQuestion.value = questions.value[0]
      startTimer()
      break

    case 'question':
      currentQuestionIndex.value = data.index
      currentQuestion.value = data.question
      timeRemaining.value = data.time_remaining || 15
      selectedOption.value = ''
      break

    case 'time_tick':
      timeRemaining.value = data.remaining
      break

    case 'score_update':
      myScore.value = data.scores[localStorage.getItem('userId')] || 0
      const opponentId = opponent.value?.id
      if (opponentId) {
        opponentScore.value = data.scores[opponentId] || 0
      }
      break

    case 'finish':
      myScore.value = data.scores[localStorage.getItem('userId')] || 0
      const oppId = opponent.value?.id
      if (oppId) opponentScore.value = data.scores[oppId] || 0

      if (data.winner_id === null) {
        resultType.value = 'draw'
      } else if (data.winner_id === parseInt(localStorage.getItem('userId') || '0')) {
        resultType.value = 'win'
      } else {
        resultType.value = 'lose'
      }

      pkPhase.value = 'result'
      stopTimer()
      disconnectWS()
      break

    case 'player_disconnected':
      resultType.value = 'win'
      pkPhase.value = 'result'
      break
  }
}

const startTimer = () => {
  timeRemaining.value = 15
  timerInterval = setInterval(() => {
    timeRemaining.value--
    if (timeRemaining.value <= 0) {
      submitAnswer()
    }
  }, 1000)
}

const stopTimer = () => {
  if (timerInterval) {
    clearInterval(timerInterval)
    timerInterval = null
  }
}

const selectOption = (option: string) => {
  selectedOption.value = option
}

const submitAnswer = () => {
  if (!currentQuestion.value || !wsClient) return

  const index = currentQuestion.value.options.indexOf(selectedOption.value)
  const answer = index >= 0 ? getOptionMarker(index) : ''

  wsClient.sendAnswer(currentQuestionIndex.value, answer)

  if (answer) {
    const correctAnswer = currentQuestion.value.answer
    if (currentQuestion.value.type === 'multi') {
      if (Array.isArray(correctAnswer) && correctAnswer.includes(answer)) {
        myCorrectCount.value++
      }
    } else if (answer === correctAnswer) {
      myCorrectCount.value++
    }
  }
}

const copyRoomId = () => {
  navigator.clipboard?.writeText(roomId.value)
}

const disconnectWS = () => {
  if (wsClient) {
    wsClient.disconnect()
    wsClient = null
  }
}

const startNewPK = () => {
  pkPhase.value = 'selection'
  roomId.value = ''
  joinRoomId.value = ''
  myScore.value = 0
  opponentScore.value = 0
  myCorrectCount.value = 0
  questions.value = []
  currentQuestionIndex.value = 0
}

const goHome = () => {
  disconnectWS()
  router.push('/home')
}

onMounted(() => {
  store.loadFavorites()
})

onUnmounted(() => {
  stopTimer()
  disconnectWS()
})
</script>

<style scoped>
.pk-page {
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
}

.subtitle {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  max-width: 400px;
  margin: 0 auto;
}

.join-section {
  display: flex;
  gap: 0.5rem;
}

.join-section .input {
  flex: 1;
  padding: 0.75rem;
  font-size: 1rem;
  text-align: center;
  text-transform: uppercase;
}

.back-button {
  margin-top: 1.5rem;
  text-align: center;
}

.room-info {
  max-width: 400px;
  margin: 0 auto;
  padding: 1.5rem;
}

.room-id-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.label {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.room-code {
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: 0.25rem;
  color: var(--primary);
}

.waiting-status {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.spinner {
  width: 1rem;
  height: 1rem;
  border: 2px solid var(--primary);
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.players-preview {
  display: flex;
  justify-content: space-around;
}

.player-slot {
  text-align: center;
}

.player-slot.empty {
  opacity: 0.5;
}

.battle-header {
  display: flex;
  justify-content: space-around;
  align-items: center;
  margin-bottom: 1rem;
}

.player-card {
  text-align: center;
}

.player-avatar {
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
  margin-bottom: 0.5rem;
}

.player-avatar.opponent {
  background: var(--error);
}

.player-name {
  font-size: 0.875rem;
  font-weight: 500;
}

.player-score {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--primary);
}

.vs-divider {
  font-size: 1.25rem;
  font-weight: 700;
}

.progress-points {
  display: flex;
  justify-content: center;
  gap: 0.25rem;
  margin-bottom: 1rem;
}

.progress-point {
  width: 1.5rem;
  height: 1.5rem;
  border-radius: 50%;
  background: var(--border);
  color: var(--text-muted);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.625rem;
}

.progress-point.answered {
  background: var(--success);
  color: white;
}

.progress-point.current {
  background: var(--primary);
  color: white;
}

.timer-bar {
  position: relative;
  height: 0.5rem;
  background: var(--border);
  border-radius: 0.25rem;
  margin-bottom: 1rem;
}

.timer-fill {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  background: var(--warning);
  border-radius: 0.25rem;
  transition: width 0.1s linear;
}

.timer-text {
  display: block;
  text-align: center;
  font-size: 0.75rem;
  color: var(--warning);
  margin-bottom: 0.5rem;
}

.question-card {
  padding: 1rem;
}

.question-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.question-number {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.question-difficulty {
  font-size: 0.625rem;
  padding: 0.125rem 0.25rem;
  border-radius: 0.25rem;
}

.question-difficulty.easy { background: rgba(34, 197, 94, 0.1); color: var(--success); }
.question-difficulty.medium { background: rgba(245, 158, 11, 0.1); color: var(--warning); }
.question-difficulty.hard { background: rgba(239, 68, 68, 0.1); color: var(--error); }

.question-content {
  font-size: 0.9375rem;
  line-height: 1.4;
  margin-bottom: 0.75rem;
}

.question-options {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem;
  background: var(--bg);
  border: 2px solid var(--border);
  border-radius: 0.375rem;
  cursor: pointer;
}

.option-item.selected {
  border-color: var(--primary);
  background: rgba(79, 70, 229, 0.1);
}

.option-marker {
  width: 1.25rem;
  height: 1.25rem;
  border-radius: 50%;
  background: var(--card-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  font-weight: 600;
}

.option-item.selected .option-marker {
  background: var(--primary);
  color: white;
}

.result-card {
  max-width: 400px;
  margin: 0 auto;
  padding: 1.5rem;
  text-align: center;
}

.result-animation {
  font-size: 2rem;
  font-weight: 700;
  margin-bottom: 1rem;
}

.result-animation.win { color: var(--success); }
.result-animation.lose { color: var(--error); }
.result-animation.draw { color: var(--text-muted); }

.result-stats {
  margin-bottom: 1rem;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 0.5rem 0;
}

.stat-label {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.stat-value {
  font-size: 1rem;
  font-weight: 600;
}

.result-actions {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
</style>