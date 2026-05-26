<template>
  <div :class="['schedule-slot', { completed: slot.is_completed }]">
    <div class="slot-time">
      {{ formatTime(slot.scheduled_start) }} - {{ formatTime(slot.scheduled_end) }}
    </div>
    <div class="slot-name">{{ taskName }}</div>
    <div v-if="slot.is_completed" class="slot-done">
      <el-icon><CircleCheckFilled /></el-icon> 已完成
    </div>
  </div>
</template>

<script setup>
defineProps({
  slot: { type: Object, required: true },
  taskName: { type: String, default: '' },
})

function formatTime(ts) {
  if (!ts) return ''
  const t = ts.includes('T') ? ts.split('T')[1] : ts.slice(11)
  return t.slice(0, 5)
}
</script>

<style scoped>
.slot-time {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}
.slot-name {
  font-weight: 500;
}
.slot-done {
  font-size: 12px;
  color: #67c23a;
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 4px;
}
</style>
