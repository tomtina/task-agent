import client from './client'

export function fetchConfig() {
  return client.get('/config')
}

export function updateConfigValue(key, value) {
  return client.put(`/config/${key}`, { key, value })
}

export function fetchLLMConfig() {
  return client.get('/config/llm/profile')
}

export function saveLLMConfig(data) {
  return client.put('/config/llm/profile', data)
}

export function testLLMConnection(data) {
  return client.post('/config/llm/test', data)
}
