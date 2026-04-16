import { defineStore } from 'pinia'
import api, { type User, type Question, type AnswerResult, type LeaderboardEntry } from '@/api'

interface GameState {
  user: User | null
  currentQuestions: Question[]
  currentIndex: number
  answers: Map<string, string | string[]>
  results: AnswerResult[]
  totalScore: number
  timeRemaining: number
  gameMode: 'level' | 'timed' | 'random' | 'pk' | 'practice' | 'challenge' | null
  comboCount: number  // 连对计数
  levelProgress: Record<string, number>  // 每个分类的星级进度
  favoriteQuestions: string[]  // 收藏的题目ID列表
}

export const useGameStore = defineStore('game', {
  state: (): GameState => ({
    user: null,
    currentQuestions: [],
    currentIndex: 0,
    answers: new Map(),
    results: [],
    totalScore: 0,
    timeRemaining: 0,
    gameMode: null,
    comboCount: 0,
    levelProgress: {},
    favoriteQuestions: []
  }),

  getters: {
    currentQuestion: (state) => state.currentQuestions[state.currentIndex] || null,
    isLastQuestion: (state) => state.currentIndex >= state.currentQuestions.length - 1,
    correctCount: (state) => state.results.filter(r => r.is_correct).length,
    accuracy: (state) => {
      const total = state.results.length
      return total > 0 ? Math.round((state.correctCount / total) * 100) : 0
    }
  },

  actions: {
    // User actions
    async login(nickname: string) {
      const response = await api.post('/user/login', { nickname }) as any
      localStorage.setItem('userId', response.user_id)
      localStorage.setItem('nickname', response.nickname)
      return response
    },

    async fetchUserStats(userId: number) {
      const user = await api.get(`/user/stats/${userId}`) as User
      this.user = user
      return user
    },

    // Question actions
    async fetchQuestions(mode: string, category?: string, difficulty?: string, count?: number) {
      const params = new URLSearchParams()
      params.append('mode', mode)
      if (category) params.append('category', category)
      if (difficulty) params.append('difficulty', difficulty)
      if (count) params.append('count', count.toString())

      const response = await api.get(`/questions?${params.toString()}`) as any
      this.currentQuestions = response.questions
      this.currentIndex = 0
      this.answers.clear()
      this.results = []
      this.totalScore = 0
      this.gameMode = mode as any
      return response.questions
    },

    // Answer actions
    async submitAnswer(questionId: string, userAnswer: string | string[], comboCount?: number, timeRemaining?: number) {
      const userId = localStorage.getItem('userId')
      if (!userId) throw new Error('请先登录')

      // Use provided combo/time or current state values
      const combo = comboCount ?? this.comboCount
      const time = timeRemaining ?? this.timeRemaining

      const result = await api.post('/answer', {
        user_id: parseInt(userId),
        question_id: questionId,
        user_answer: userAnswer,
        combo_count: combo,
        time_remaining: time,
        mode: this.gameMode || ''
      }) as AnswerResult

      this.answers.set(questionId, userAnswer)
      this.results.push(result)
      this.totalScore = result.total_score

      // Update combo count based on result
      if (result.is_correct) {
        this.comboCount++
      } else {
        this.comboCount = 0
      }

      return result
    },

    nextQuestion() {
      if (this.currentIndex < this.currentQuestions.length - 1) {
        this.currentIndex++
        return true
      }
      return false
    },

    // Leaderboard actions
    async fetchLeaderboard(type: string = 'total', limit: number = 20) {
      const response = await api.get(`/leaderboard?type=${type}&limit=${limit}`) as any
      return response.leaderboard as LeaderboardEntry[]
    },

    async fetchUserRank(userId: number, type: string = 'total') {
      const response = await api.get(`/leaderboard/user/${userId}?type=${type}`) as any
      return response
    },

    // Reset game state
    resetGame() {
      this.currentQuestions = []
      this.currentIndex = 0
      this.answers.clear()
      this.results = []
      this.totalScore = 0
      this.timeRemaining = 0
      this.gameMode = null
      this.comboCount = 0
    },

    // Level progress actions
    loadLevelProgress() {
      const stored = localStorage.getItem('levelProgress')
      if (stored) {
        try {
          this.levelProgress = JSON.parse(stored)
        } catch (e) {
          this.levelProgress = {}
        }
      }
    },

    saveLevelProgress(category: string, stars: number) {
      this.levelProgress[category] = stars
      localStorage.setItem('levelProgress', JSON.stringify(this.levelProgress))
    },

    // Favorites actions
    loadFavorites() {
      const stored = localStorage.getItem('favoriteQuestions')
      if (stored) {
        try {
          this.favoriteQuestions = JSON.parse(stored)
        } catch (e) {
          this.favoriteQuestions = []
        }
      }
    },

    toggleFavorite(questionId: string) {
      const index = this.favoriteQuestions.indexOf(questionId)
      if (index >= 0) {
        this.favoriteQuestions.splice(index, 1)
      } else {
        this.favoriteQuestions.push(questionId)
      }
      localStorage.setItem('favoriteQuestions', JSON.stringify(this.favoriteQuestions))
    },

    isFavorite(questionId: string): boolean {
      return this.favoriteQuestions.includes(questionId)
    }
  }
})