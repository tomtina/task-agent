<template>
  <div class="timeline-container">
    <div class="timeline-header">
      <el-button @click="prevDay" :icon="'ArrowLeft'" circle size="small" />
      <el-date-picker
        v-model="currentDate"
        @update:model-value="dateChanged"
        value-format="YYYY-MM-DD"
        style="width: 180px"
      />
      <el-button @click="nextDay" :icon="'ArrowRight'" circle size="small" />
    </div>

    <div v-if="slots.length === 0" class="empty-state">
      <el-icon :size="36"><Calendar /></el-icon>
      <p>当天暂无排期任务</p>
    </div>

    <div v-else class="timeline">
      <ScheduleSlot
        v-for="slot in sortedSlots"
        :key="slot.id"
        :slot="slot"
        :task-name="getTaskName(slot.task_id)"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import ScheduleSlot from './ScheduleSlot.vue'

const props = defineProps({
  schedules: { type: Array, default: () => [] },
  tasks: { type: Array, default: () => [] },
})

const emit = defineEmits(['date-change'])

const currentDate = ref(new Date().toISOString().slice(0, 10))

function prevDay() {
  const d = new Date(currentDate.value)
  d.setDate(d.getDate() - 1)
  currentDate.value = d.toISOString().slice(0, 10)
  dateChanged(currentDate.value)
}

function nextDay() {
  const d = new Date(currentDate.value)
  d.setDate(d.getDate() + 1)
  currentDate.value = d.toISOString().slice(0, 10)
  dateChanged(currentDate.value)
}

function dateChanged(val) {
  emit('date-change', val)
}

const slots = computed(() => {
  return props.schedules.filter((s) => s.scheduled_start.startsWith(currentDate.value))
})

const sortedSlots = computed(() => {
  return [...slots.value].sort((a, b) => a.scheduled_start.localeCompare(b.scheduled_start))
})

function getTaskName(taskId) {
  const task = props.tasks.find((t) => t.id === taskId)
  return task ? task.name : `Task #${taskId}`
}
</script>

<style scoped>
.timeline-container {
  max-width: 800px;
}
.timeline-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
}
.timeline {
  border-left: 2px solid #dcdfe6;
  padding-left: 20px;
}
</style>
