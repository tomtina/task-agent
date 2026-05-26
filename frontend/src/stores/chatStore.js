import { defineStore } from 'pinia'
import { sendMessage, confirmTask } from '../api/chat'
import { useTaskStore } from './taskStore'

export const useChatStore = defineStore('chat', {
  state: () => ({
    messages: [],
    isLoading: false,
    sessionId: null,
    pendingConfirmation: null,
  }),

  actions: {
    generateId() {
      return 'msg_' + Date.now() + '_' + Math.random().toString(36).slice(2, 8)
    },

    addMessage(role, content, type = 'text', data = null) {
      this.messages.push({
        id: this.generateId(),
        role,
        content,
        type,
        data,
        timestamp: new Date().toISOString(),
      })
    },

    async sendMessage(text) {
      this.addMessage('user', text)
      this.isLoading = true

      try {
        const response = await sendMessage(text, this.sessionId)
        this.sessionId = response.session_id

        if (response.type === 'task_confirmation') {
          this.pendingConfirmation = {
            ...response.data,
            sessionId: response.session_id,
          }
          this.addMessage('assistant', response.content, 'task_confirmation', response.data)
        } else if (response.type === 'error') {
          this.addMessage('assistant', response.content, 'error')
        } else {
          this.addMessage('assistant', response.content, 'text')
        }
      } catch (err) {
        this.addMessage('assistant', '抱歉，处理请求时遇到错误，请稍后重试。', 'error')
      } finally {
        this.isLoading = false
      }
    },

    async confirmTask(taskData) {
      this.isLoading = true
      this.pendingConfirmation = null

      try {
        const response = await confirmTask({
          session_id: this.sessionId,
          ...taskData,
        })
        this.addMessage('assistant', response.message || '任务已创建', 'text')

        // Refresh the task store
        const taskStore = useTaskStore()
        await taskStore.fetchTasks()
      } catch (err) {
        this.addMessage('assistant', '任务创建失败，请重试。', 'error')
      } finally {
        this.isLoading = false
      }
    },

    rejectTask() {
      this.pendingConfirmation = null
      this.addMessage('assistant', '已取消，你可以重新描述任务。', 'text')
    },

    clearMessages() {
      this.messages = []
      this.pendingConfirmation = null
    },
  },
})
