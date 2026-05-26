<template>
  <div>
    <div class="page-header">
      <h2>复盘统计</h2>
      <el-date-picker
        v-model="selectedDate"
        @update:model-value="onDateChange"
        value-format="YYYY-MM-DD"
        style="width: 180px"
      />
    </div>

    <LoadingState v-if="reviewStore.isLoading" />

    <template v-else-if="reviewStore.dailyReview">
      <div class="stat-cards">
        <div class="stat-card">
          <div class="stat-value">{{ reviewStore.dailyReview.total_tasks }}</div>
          <div class="stat-label">总任务数</div>
        </div>
        <div class="stat-card">
          <div class="stat-value" style="color: #67c23a;">{{ reviewStore.dailyReview.completed_tasks }}</div>
          <div class="stat-label">已完成</div>
        </div>
        <div class="stat-card">
          <div class="stat-value" style="color: #f56c6c;">{{ reviewStore.dailyReview.overdue_tasks }}</div>
          <div class="stat-label">已逾期</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ formatPercent(reviewStore.dailyReview.completion_rate) }}</div>
          <div class="stat-label">完成率</div>
        </div>
      </div>

      <el-card v-if="reviewStore.dailyReview.summary" style="margin-top: 16px;">
        <template #header>AI 总结</template>
        <p>{{ reviewStore.dailyReview.summary }}</p>
      </el-card>

      <el-card v-if="reviewStore.weeklyStats" style="margin-top: 16px;">
        <template #header>本周概览 ({{ reviewStore.weeklyStats.start_date }} ~ {{ reviewStore.weeklyStats.end_date }})</template>
        <el-row :gutter="20">
          <el-col :span="6">
            <div class="stat-card" style="box-shadow: none;">
              <div class="stat-value" style="font-size: 24px;">{{ reviewStore.weeklyStats.total_tasks }}</div>
              <div class="stat-label">总任务</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card" style="box-shadow: none;">
              <div class="stat-value" style="font-size: 24px; color: #67c23a;">{{ reviewStore.weeklyStats.completed_tasks }}</div>
              <div class="stat-label">已完成</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card" style="box-shadow: none;">
              <div class="stat-value" style="font-size: 24px; color: #f56c6c;">{{ reviewStore.weeklyStats.overdue_tasks }}</div>
              <div class="stat-label">逾期</div>
            </div>
          </el-col>
          <el-col :span="6">
            <div class="stat-card" style="box-shadow: none;">
              <div class="stat-value" style="font-size: 24px;">{{ formatPercent(reviewStore.weeklyStats.avg_completion_rate) }}</div>
              <div class="stat-label">平均完成率</div>
            </div>
          </el-col>
        </el-row>
      </el-card>
    </template>

    <div v-else class="empty-state">
      <el-icon :size="48"><DataAnalysis /></el-icon>
      <p>暂无复盘数据</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useReviewStore } from '../stores/reviewStore'
import LoadingState from '../components/common/LoadingState.vue'

const reviewStore = useReviewStore()
const selectedDate = ref(new Date().toISOString().slice(0, 10))

onMounted(async () => {
  await Promise.all([
    reviewStore.fetchDaily(selectedDate.value),
    reviewStore.fetchWeekly(),
  ])
})

function onDateChange(date) {
  reviewStore.fetchDaily(date)
}

function formatPercent(rate) {
  if (rate == null) return '--'
  return Math.round(rate * 100) + '%'
}
</script>
