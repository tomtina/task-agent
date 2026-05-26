<template>
  <div class="chat-view">
    <ChatPanel
      :messages="chatStore.messages"
      :loading="chatStore.isLoading"
      @send="chatStore.sendMessage"
      @confirm="chatStore.confirmTask"
      @reject="chatStore.rejectTask"
    />
    <ChatInput
      :disabled="chatStore.isLoading"
      :loading="chatStore.isLoading"
      @send="chatStore.sendMessage"
    />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useChatStore } from '../stores/chatStore'
import ChatPanel from '../components/chat/ChatPanel.vue'
import ChatInput from '../components/chat/ChatInput.vue'

const chatStore = useChatStore()
</script>

<style scoped>
.chat-view {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 96px);
  max-width: 720px;
  margin: 0 auto;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.08);
  overflow: hidden;
}
</style>
