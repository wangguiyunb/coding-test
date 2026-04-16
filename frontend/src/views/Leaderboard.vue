<template>
  <div class="leaderboard-page">
    <div class="leaderboard-container">
      <h1 class="page-title">排行榜</h1>

      <!-- Tabs -->
      <div class="tabs">
        <button
          :class="['tab', activeTab === 'total' ? 'active' : '']"
          @click="switchTab('total')"
        >
          总分榜
        </button>
        <button
          :class="['tab', activeTab === 'level' ? 'active' : '']"
          @click="switchTab('level')"
        >
          闯关榜
        </button>
        <button
          :class="['tab', activeTab === 'pk' ? 'active' : '']"
          @click="switchTab('pk')"
        >
          PK榜
        </button>
      </div>

      <!-- Podium for Top 3 -->
      <div v-if="leaderboard.length >= 3" class="podium">
        <div class="podium-item second">
          <div class="podium-avatar">{{ leaderboard[1]?.nickname?.charAt(0) }}</div>
          <div class="podium-name">{{ leaderboard[1]?.nickname }}</div>
          <div class="podium-score">{{ leaderboard[1]?.score }}</div>
          <div class="podium-stand">🥈</div>
        </div>
        <div class="podium-item first">
          <div class="podium-avatar">{{ leaderboard[0]?.nickname?.charAt(0) }}</div>
          <div class="podium-name">{{ leaderboard[0]?.nickname }}</div>
          <div class="podium-score">{{ leaderboard[0]?.score }}</div>
          <div class="podium-stand">🥇</div>
        </div>
        <div class="podium-item third">
          <div class="podium-avatar">{{ leaderboard[2]?.nickname?.charAt(0) }}</div>
          <div class="podium-name">{{ leaderboard[2]?.nickname }}</div>
          <div class="podium-score">{{ leaderboard[2]?.score }}</div>
          <div class="podium-stand">🥉</div>
        </div>
      </div>

      <!-- List for 4-50 -->
      <div class="leaderboard-list">
        <div
          v-for="entry in leaderboard.slice(3)"
          :key="entry.user_id"
          :class="['leaderboard-item card', entry.user_id === currentUserId ? 'highlight' : '']"
        >
          <div class="item-rank">
            <span class="rank-number">#{{ entry.rank }}</span>
          </div>
          <div class="item-user">
            <span class="user-level-icon">{{ getLevelIcon(entry.level_index) }}</span>
            <span class="user-name">{{ entry.nickname }}</span>
            <span class="user-level">{{ entry.level }}</span>
          </div>
          <div class="item-score">
            <span class="score-value">{{ entry.score }}</span>
            <span class="score-unit">{{ activeTab === 'pk' ? '胜' : activeTab === 'level' ? '星' : '分' }}</span>
          </div>
          <div class="item-accuracy">
            {{ entry.accuracy }}%
          </div>
        </div>
      </div>

      <!-- My Rank (sticky at bottom) -->
      <div class="my-rank-sticky">
        <div class="my-rank card">
          <div class="rank-header">我的排名</div>
          <div class="rank-info">
            <span class="rank-position">#{{ myRank }}</span>
            <span class="rank-score">{{ myScore }} {{ activeTab === 'pk' ? '胜场' : activeTab === 'level' ? '星' : '分' }}</span>
          </div>
        </div>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="loading-state">
        加载排行榜中...
      </div>

      <!-- Back Button -->
      <button class="btn btn-secondary mt-3" @click="goBack">
        返回首页
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGameStore } from '@/store'
import type { LeaderboardEntry } from '@/api'

const router = useRouter()
const store = useGameStore()

const activeTab = ref('total')
const leaderboard = ref<LeaderboardEntry[]>([])
const myRank = ref(0)
const myScore = ref(0)
const loading = ref(false)

const currentUserId = parseInt(localStorage.getItem('userId') || '0')

const rankBadges = ['🥇', '🥈', '🥉']
const levelIcons = ['🌱', '🌿', '🌳', '🏠', '🏛️', '👑', '⚡', '🌟']

const getRankBadge = (rank: number) => rankBadges[rank - 1] || ''
const getLevelIcon = (index: number) => levelIcons[index] || '🌱'

const switchTab = async (tab: string) => {
  activeTab.value = tab
  await fetchLeaderboard()
}

const fetchLeaderboard = async () => {
  loading.value = true
  try {
    leaderboard.value = await store.fetchLeaderboard(activeTab.value, 50)

    const myEntry = leaderboard.value.find(e => e.user_id === currentUserId)
    if (myEntry) {
      myRank.value = myEntry.rank
      myScore.value = myEntry.score
    } else {
      const rankInfo = await store.fetchUserRank(currentUserId, activeTab.value)
      myRank.value = rankInfo.rank
      myScore.value = rankInfo.score
    }
  } catch (e) {
    console.error('Failed to fetch leaderboard')
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.push('/home')
}

onMounted(() => {
  fetchLeaderboard()
})
</script>

<style scoped>
.leaderboard-page {
  min-height: 100vh;
  padding: 1rem;
  background: var(--bg);
}

.leaderboard-container {
  max-width: 600px;
  margin: 0 auto;
}

.page-title {
  text-align: center;
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: 1rem;
}

.tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.tab {
  flex: 1;
  padding: 0.75rem;
  font-size: 0.875rem;
  font-weight: 500;
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 0.5rem;
  cursor: pointer;
}

.tab.active {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}

.my-rank {
  padding: 1rem;
  margin-bottom: 1rem;
}

.rank-header {
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-bottom: 0.5rem;
}

.rank-info {
  display: flex;
  justify-content: space-between;
}

.rank-position {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--primary);
}

.rank-score {
  font-size: 1rem;
  color: var(--text);
}

.leaderboard-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.leaderboard-item {
  padding: 0.75rem 1rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.leaderboard-item.highlight {
  background: rgba(79, 70, 229, 0.1);
  border: 1px solid var(--primary);
}

.item-rank {
  width: 2rem;
  text-align: center;
}

.rank-badge {
  font-size: 1.25rem;
}

.rank-badge.rank-1 {
  color: #ffd700;
}

.rank-badge.rank-2 {
  color: #c0c0c0;
}

.rank-badge.rank-3 {
  color: #cd7f32;
}

.rank-number {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-muted);
}

.item-user {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.user-level-icon {
  font-size: 1rem;
}

.user-name {
  font-size: 0.9375rem;
  font-weight: 500;
}

.user-level {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.item-score {
  width: 3rem;
  text-align: right;
}

.score-value {
  font-size: 0.9375rem;
  font-weight: 600;
}

.score-unit {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.item-accuracy {
  width: 2rem;
  font-size: 0.75rem;
  color: var(--text-muted);
}

.loading-state {
  text-align: center;
  padding: 2rem;
  color: var(--text-muted);
}

.podium {
  display: flex;
  justify-content: center;
  align-items: flex-end;
  gap: 0.5rem;
  margin-bottom: 1.5rem;
  padding: 1rem 0;
}

.podium-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100px;
}

.podium-item.first {
  order: 2;
}

.podium-item.second {
  order: 1;
}

.podium-item.third {
  order: 3;
}

.podium-avatar {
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

.podium-item.first .podium-avatar {
  width: 3.5rem;
  height: 3.5rem;
  background: linear-gradient(135deg, #ffd700 0%, #ffec80 100%);
  font-size: 1.5rem;
}

.podium-item.second .podium-avatar {
  background: linear-gradient(135deg, #c0c0c0 0%, #e8e8e8 100%);
}

.podium-item.third .podium-avatar {
  background: linear-gradient(135deg, #cd7f32 0%, #daa06d 100%);
}

.podium-name {
  font-size: 0.875rem;
  font-weight: 500;
  margin-bottom: 0.25rem;
}

.podium-score {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.podium-stand {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  margin-top: 0.5rem;
  border-radius: 0.25rem 0.25rem 0 0;
}

.podium-item.first .podium-stand {
  height: 4rem;
  background: linear-gradient(180deg, rgba(255, 215, 0, 0.3) 0%, rgba(255, 215, 0, 0.1) 100%);
}

.podium-item.second .podium-stand {
  height: 3rem;
  background: linear-gradient(180deg, rgba(192, 192, 192, 0.3) 0%, rgba(192, 192, 192, 0.1) 100%);
}

.podium-item.third .podium-stand {
  height: 2.5rem;
  background: linear-gradient(180deg, rgba(205, 127, 50, 0.3) 0%, rgba(205, 127, 50, 0.1) 100%);
}

.my-rank-sticky {
  position: sticky;
  bottom: 0;
  background: var(--bg);
  padding: 0.5rem 0;
  z-index: 10;
}
</style>