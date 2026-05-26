<template>
  <div class="task-card" @click="$emit('click', task)">
    <div class="task-card-top">
      <PriorityBadge :priority="task.priority" />
      <el-tag
        v-if="task.deadline"
        :type="isOverdue ? 'danger' : ''"
        size="small"
        effect="plain"
      >
        {{ formatDeadline(task.deadline) }}
      </el-tag>
    </div>
    <div class="task-card-name">{{ task.name }}</div>
    <div class="task-card-meta">
      <span v-if="task.estimated_duration">
        <el-icon><Clock /></el-icon> {{ task.estimated_duration }}min
      </span>
      <span v-if="task.labels?.length">
        <el-tag
          v-for="label in task.labels"
          :key="label"
          size="small"
          type="info"
          effect="plain"
        >
          {{ label }}
        </el-tag>
      </span>
    </div>
  </div>
</template>

<script setup>
import PriorityBadge from '../common/PriorityBadge.vue'

const props = defineProps({
  task: { type: Object, required: true },
})

defineEmits(['click'])

const isOverdue = false // computed from deadline vs now

function formatDeadline(d) {
  if (!d) return ''
  const dt = new Date(d)
  return dt.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
}
</script>

<style scoped>
.task-card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.task-card-name {
  font-weight: 500;
  margin-bottom: 4px;
}
.task-card-meta {
  display: flex;
  gap: 8px;
  align-items: center;
  font-size: 12px;
  color: #909399;
}
</style>
