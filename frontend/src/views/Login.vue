<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-header">
        <h1 class="login-title">程序员面试答题小游戏</h1>
        <p class="login-subtitle">测试你的编程知识，提升技术能力</p>
      </div>

      <div class="login-form card">
        <div class="form-group">
          <label class="form-label">请输入昵称</label>
          <input
            v-model="nickname"
            type="text"
            class="input"
            placeholder="输入你的昵称"
            maxlength="20"
            @keyup.enter="handleLogin"
          />
        </div>

        <button
          class="btn btn-primary w-full"
          :disabled="!nickname.trim() || loading"
          @click="handleLogin"
        >
          {{ loading ? '登录中...' : '开始答题' }}
        </button>

        <div v-if="error" class="error-message mt-2">
          {{ error }}
        </div>
      </div>

      <div class="login-features">
        <div class="feature-item">
          <span class="feature-icon">📚</span>
          <span class="feature-text">海量题库</span>
        </div>
        <div class="feature-item">
          <span class="feature-icon">🎮</span>
          <span class="feature-text">三种模式</span>
        </div>
        <div class="feature-item">
          <span class="feature-icon">⚔️</span>
          <span class="feature-text">PK对战</span>
        </div>
        <div class="feature-item">
          <span class="feature-icon">🏆</span>
          <span class="feature-text">排行榜</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '@/store'

const router = useRouter()
const store = useGameStore()

const nickname = ref('')
const loading = ref(false)
const error = ref('')

const handleLogin = async () => {
  if (!nickname.value.trim()) {
    error.value = '请输入昵称'
    return
  }

  loading.value = true
  error.value = ''

  try {
    const response = await store.login(nickname.value.trim())
    await store.fetchUserStats(response.user_id)
    router.push('/home')
  } catch (e: any) {
    error.value = e.message || '登录失败,请重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
}

.login-container {
  width: 100%;
  max-width: 400px;
}

.login-header {
  text-align: center;
  margin-bottom: 2rem;
}

.login-title {
  font-size: 1.75rem;
  font-weight: 700;
  color: white;
  margin-bottom: 0.5rem;
}

.login-subtitle {
  font-size: 0.875rem;
  color: rgba(255, 255, 255, 0.8);
}

.login-form {
  padding: 1.5rem;
}

.form-group {
  margin-bottom: 1rem;
}

.form-label {
  display: block;
  font-size: 0.875rem;
  color: var(--text-light);
  margin-bottom: 0.5rem;
}

.error-message {
  color: var(--error);
  font-size: 0.875rem;
  text-align: center;
}

.login-features {
  display: flex;
  justify-content: space-around;
  margin-top: 2rem;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
}

.feature-icon {
  font-size: 1.5rem;
}

.feature-text {
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.8);
}
</style>