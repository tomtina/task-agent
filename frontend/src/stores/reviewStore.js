import { defineStore } from 'pinia'
import { fetchDailyReview, fetchWeeklyReview } from '../api/reviews'

export const useReviewStore = defineStore('reviews', {
  state: () => ({
    dailyReview: null,
    weeklyStats: null,
    selectedDate: new Date().toISOString().slice(0, 10),
    isLoading: false,
  }),

  actions: {
    async fetchDaily(date = null) {
      this.isLoading = true
      try {
        this.dailyReview = await fetchDailyReview(date || this.selectedDate)
      } finally {
        this.isLoading = false
      }
    },

    async fetchWeekly(endDate = null) {
      this.isLoading = true
      try {
        this.weeklyStats = await fetchWeeklyReview(endDate)
      } finally {
        this.isLoading = false
      }
    },

    setSelectedDate(date) {
      this.selectedDate = date
    },
  },
})
