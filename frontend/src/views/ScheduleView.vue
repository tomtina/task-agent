<template>
  <div>
    <div class="page-header">
      <h2>日程安排</h2>
    </div>

    <LoadingState v-if="loading" />

    <TimelineView
      v-else
      :schedules="scheduleStore.schedules"
      :tasks="taskStore.tasks"
      @date-change="onDateChange"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useScheduleStore } from '../stores/scheduleStore'
import { useTaskStore } from '../stores/taskStore'
import TimelineView from '../components/schedule/TimelineView.vue'
import LoadingState from '../components/common/LoadingState.vue'

const scheduleStore = useScheduleStore()
const taskStore = useTaskStore()
const loading = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    await Promise.all([
      scheduleStore.fetchSchedules(),
      taskStore.fetchTasks(),
    ])
  } finally {
    loading.value = false
  }
})

function onDateChange(date) {
  scheduleStore.setSelectedDate(date)
}
</script>
