import { defineStore } from 'pinia'
import { fetchConfig, updateConfigValue, fetchLLMConfig, saveLLMConfig, testLLMConnection } from '../api/config'

export const useConfigStore = defineStore('config', {
  state: () => ({
    configMap: {},
    llm: {
      provider: 'deepseek',
      api_key: '',
      model: '',
      base_url: '',
      temperature: 0.1,
    },
    isLoading: false,
  }),

  getters: {
    workingHoursStart: (state) => parseJSON(state.configMap['working_hours_start']) || '09:00',
    workingHoursEnd: (state) => parseJSON(state.configMap['working_hours_end']) || '18:00',
    breakTimeMinutes: (state) => parseJSON(state.configMap['break_time_minutes']) || 30,
    workingDays: (state) => parseJSON(state.configMap['preferred_working_days']) || [0, 1, 2, 3, 4],
  },

  actions: {
    async fetchConfig() {
      this.isLoading = true
      try {
        const [general, llm] = await Promise.all([
          fetchConfig(),
          fetchLLMConfig().catch(() => null),
        ])
        this.configMap = {}
        for (const item of general) {
          this.configMap[item.key] = item.value
        }
        if (llm) {
          this.llm = { ...this.llm, ...llm }
        }
      } finally {
        this.isLoading = false
      }
    },

    async updateConfig(key, value) {
      const strValue = typeof value === 'string' ? value : JSON.stringify(value)
      await updateConfigValue(key, strValue)
      this.configMap[key] = strValue
    },

    async saveLLMConfig(data) {
      const result = await saveLLMConfig(data)
      this.llm = { ...this.llm, ...data }
      return result
    },

    async testLLMConnection(data) {
      return await testLLMConnection(data)
    },
  },
})

function parseJSON(str) {
  if (!str) return null
  try {
    return JSON.parse(str)
  } catch {
    return null
  }
}
