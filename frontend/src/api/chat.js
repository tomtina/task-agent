import client from './client'

export function sendMessage(message, sessionId = null) {
  return client.post('/chat', { message, session_id: sessionId })
}

export function confirmTask(data) {
  return client.post('/chat/confirm', data)
}
