import axios from 'axios'

// Create axios instance with base URL
const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor - add user_id header if available
api.interceptors.request.use(
  (config) => {
    const userId = localStorage.getItem('userId')
    if (userId) {
      config.headers['X-User-Id'] = userId
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor - handle errors
api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    if (error.response) {
      // Server responded with error
      const message = error.response.data?.detail || '请求失败'
      return Promise.reject(new Error(message))
    } else if (error.request) {
      // Request made but no response
      return Promise.reject(new Error('网络错误,请检查连接'))
    } else {
      // Error setting up request
      return Promise.reject(new Error('请求配置错误'))
    }
  }
)

export default api

// API type definitions
export interface User {
  user_id: number
  nickname: string
  total_score: number
  correct_count: number
  wrong_count: number
  accuracy: number
  level: string
  level_index: number
  pk_win_count: number
  pk_lose_count: number
  created_at: string
}

export interface Question {
  id: string
  category: string
  type: 'single' | 'judge' | 'multi'
  difficulty: 'easy' | 'medium' | 'hard'
  content: string
  options: string[]
  answer: string | string[]
  explanation: string
}

export interface AnswerResult {
  question_id: string
  user_answer: string | string[]
  correct_answer: string | string[]
  is_correct: boolean
  score: number
  explanation: string
  total_score: number
}

export interface LeaderboardEntry {
  rank: number
  user_id: number
  nickname: string
  score: number
  level: string
  level_index: number
  accuracy: number
}