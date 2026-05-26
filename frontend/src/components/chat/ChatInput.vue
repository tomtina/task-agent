<template>
  <div class="chat-input-area">
    <el-input
      v-model="inputText"
      type="textarea"
      :rows="2"
      placeholder="输入任务描述，例如：周三前完成项目方案，大概3小时，高优先级..."
      @keydown.enter.exact.prevent="handleSend"
      :disabled="disabled"
      resize="none"
    />
    <el-button
      type="primary"
      :disabled="!inputText.trim() || disabled"
      @click="handleSend"
      :loading="loading"
      class="send-btn"
    >
      <el-icon v-if="!loading"><Promotion /></el-icon>
      <span v-if="!loading">发送</span>
    </el-button>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  disabled: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['send'])

const inputText = ref('')

function handleSend() {
  const text = inputText.value.trim()
  if (!text) return
  emit('send', text)
  inputText.value = ''
}
</script>

<style scoped>
.chat-input-area {
  display: flex;
  gap: 8px;
  align-items: flex-end;
  padding: 12px 0;
  border-top: 1px solid #e4e7ed;
  background: #fff;
}
.send-btn {
  flex-shrink: 0;
}
</style>
