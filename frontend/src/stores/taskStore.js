import { defineStore } from 'pinia'
import { fetchTasks, fetchTask, createTask, updateTask, deleteTask, completeTask, updateProgress } from '../api/tasks'

export const useTaskStore = defineStore('tasks', {
  state: () => ({
    tasks: [],
    currentTask: null,
    isLoading: false,
    filters: {
      status: null,
      priorityMin: null,
      search: null,
    },
  }),

  getters: {
    tasksByStatus: (state) => (status) => state.tasks.filter((t) => t.status === status),

    todayTasks: (state) => {
      const today = new Date().toISOString().slice(0, 10)
      return state.tasks.filter((t) => t.deadline && t.deadline.startsWith(today))
    },

    overdueTasks: (state) => {
      const now = new Date().toISOString()
      return state.tasks.filter(
        (t) => t.deadline && t.deadline < now && t.status !== 'completed' && t.status !== 'cancelled',
      )
    },
  },

  actions: {
    async fetchTasks(params = {}) {
      this.isLoading = true
      try {
        const data = await fetchTasks({ ...this.filters, ...params })
        this.tasks = data
      } finally {
        this.isLoading = false
      }
    },

    async fetchTask(id) {
      this.isLoading = true
      try {
        this.currentTask = await fetchTask(id)
      } finally {
        this.isLoading = false
      }
    },

    async createTask(data) {
      const task = await createTask(data)
      this.tasks.unshift(task)
      return task
    },

    async updateTask(id, data) {
      const task = await updateTask(id, data)
      const idx = this.tasks.findIndex((t) => t.id === id)
      if (idx !== -1) this.tasks[idx] = task
      return task
    },

    async deleteTask(id) {
      await deleteTask(id)
      this.tasks = this.tasks.filter((t) => t.id !== id)
    },

    async completeTask(id) {
      const task = await completeTask(id)
      const idx = this.tasks.findIndex((t) => t.id === id)
      if (idx !== -1) this.tasks[idx] = task
      return task
    },

    async updateProgress(id, note) {
      const task = await updateProgress(id, note)
      const idx = this.tasks.findIndex((t) => t.id === id)
      if (idx !== -1) this.tasks[idx] = task
      return task
    },

    setFilters(filters) {
      this.filters = { ...this.filters, ...filters }
    },
  },
})
