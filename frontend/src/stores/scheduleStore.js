import { defineStore } from 'pinia'
import { fetchSchedules, fetchTodaySchedule } from '../api/schedules'

export const useScheduleStore = defineStore('schedules', {
  state: () => ({
    schedules: [],
    selectedDate: new Date().toISOString().slice(0, 10),
    isLoading: false,
  }),

  getters: {
    todaySchedules: (state) => {
      const today = state.selectedDate
      return state.schedules.filter((s) => s.scheduled_start.startsWith(today))
    },

    schedulesByDate: (state) => {
      const grouped = {}
      for (const s of state.schedules) {
        const d = s.scheduled_start.slice(0, 10)
        if (!grouped[d]) grouped[d] = []
        grouped[d].push(s)
      }
      return grouped
    },
  },

  actions: {
    async fetchSchedules(params = {}) {
      this.isLoading = true
      try {
        this.schedules = await fetchSchedules(params)
      } finally {
        this.isLoading = false
      }
    },

    async fetchToday() {
      this.isLoading = true
      try {
        this.schedules = await fetchTodaySchedule()
      } finally {
        this.isLoading = false
      }
    },

    setSelectedDate(date) {
      this.selectedDate = date
    },
  },
})
