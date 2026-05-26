<template>
  <div :class="['chat-message', message.role]">
    <div class="message-text">{{ message.content }}</div>
    <div class="message-time">{{ formatTime(message.timestamp) }}</div>
  </div>
</template>

<script setup>
defineProps({
  message: { type: Object, required: true },
})

function formatTime(ts) {
  if (!ts) return ''
  const d = new Date(ts)
  return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}
</script>

<style scoped>
.message-text {
  white-space: pre-wrap;
  word-break: break-word;
}
.message-time {
  font-size: 11px;
  opacity: 0.5;
  margin-top: 4px;
  text-align: right;
}
</style>
