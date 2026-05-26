<template>
  <div class="kanban-board">
    <KanbanColumn
      v-for="col in columns"
      :key="col.status"
      :title="col.title"
      :tasks="tasksByStatus(col.status)"
      @task-click="$emit('task-click', $event)"
    />
  </div>
</template>

<script setup>
import KanbanColumn from './KanbanColumn.vue'

const props = defineProps({
  tasks: { type: Array, default: () => [] },
})

defineEmits(['task-click'])

const columns = [
  { status: 'pending', title: '待处理' },
  { status: 'in_progress', title: '进行中' },
  { status: 'completed', title: '已完成' },
  { status: 'cancelled', title: '已取消' },
]

function tasksByStatus(status) {
  if (!props.tasks) return []
  return props.tasks.filter((t) => t.status === status)
}
</script>

<style scoped>
.kanban-board {
  display: flex;
  gap: 16px;
  overflow-x: auto;
  padding-bottom: 16px;
  min-height: 400px;
}
</style>
