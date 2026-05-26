<template>
  <div class="kanban-column">
    <div class="kanban-column-header">
      <span>{{ title }} ({{ tasks.length }})</span>
    </div>
    <div v-if="tasks.length === 0" class="column-empty">暂无任务</div>
    <TaskCard
      v-for="task in tasks"
      :key="task.id"
      :task="task"
      @click="$emit('task-click', task)"
    />
  </div>
</template>

<script setup>
import TaskCard from './TaskCard.vue'

defineProps({
  title: { type: String, required: true },
  tasks: { type: Array, default: () => [] },
})

defineEmits(['task-click'])
</script>

<style scoped>
.kanban-column {
  flex: 1;
  min-width: 260px;
  background: #f0f2f5;
  border-radius: 8px;
  padding: 12px;
}
.kanban-column-header {
  font-weight: 600;
  padding: 8px 0 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.column-empty {
  text-align: center;
  color: #c0c4cc;
  padding: 24px;
  font-size: 13px;
}
</style>
