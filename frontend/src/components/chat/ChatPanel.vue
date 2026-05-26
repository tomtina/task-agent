<template>
  <div class="chat-panel" ref="panelRef">
    <div v-if="messages.length === 0" class="empty-state">
      <el-icon :size="48"><ChatLineSquare /></el-icon>
      <p style="margin-top: 12px; color: #909399;">输入你的任务描述，AI 助手会帮你管理一切</p>
      <div class="quick-examples">
        <el-tag
          v-for="example in examples"
          :key="example"
          class="example-tag"
          @click="$emit('send', example)"
        >
          {{ example }}
        </el-tag>
      </div>
    </div>

    <div v-for="msg in messages" :key="msg.id">
      <template v-if="msg.type === 'task_confirmation'">
        <TaskConfirmCard
          :data="msg.data"
          :disabled="loading"
          @confirm="(d) => $emit('confirm', d)"
          @reject="$emit('reject')"
        />
      </template>
      <template v-else>
        <ChatMessage :message="msg" />
      </template>
    </div>

    <div v-if="loading" class="typing-indicator">
      <span></span><span></span><span></span>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import ChatMessage from './ChatMessage.vue'
import TaskConfirmCard from './TaskConfirmCard.vue'

const props = defineProps({
  messages: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
})

defineEmits(['send', 'confirm', 'reject'])

const panelRef = ref(null)

const examples = [
  '周三前完成项目方案，大概3小时，高优先级',
  '明天下午2点参加周会，1小时',
  '我这周有哪些待办任务？',
]

watch(
  () => props.messages.length,
  () => {
    nextTick(() => {
      if (panelRef.value) {
        panelRef.value.scrollTop = panelRef.value.scrollHeight
      }
    })
  },
)
</script>

<style scoped>
.chat-panel {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  background: #fafafa;
}

.quick-examples {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 16px;
  justify-content: center;
}

.example-tag {
  cursor: pointer;
  transition: transform 0.15s;
}

.example-tag:hover {
  transform: translateY(-1px);
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #c0c4cc;
  animation: typing 1.4s infinite ease-in-out both;
}

.typing-indicator span:nth-child(1) { animation-delay: 0s; }
.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}
</style>
