import client from './client'

export function fetchTasks(params = {}) {
  return client.get('/tasks', { params })
}

export function fetchTask(id) {
  return client.get(`/tasks/${id}`)
}

export function createTask(data) {
  return client.post('/tasks', data)
}

export function updateTask(id, data) {
  return client.put(`/tasks/${id}`, data)
}

export function deleteTask(id) {
  return client.delete(`/tasks/${id}`)
}

export function updateProgress(id, progressNote) {
  return client.post(`/tasks/${id}/progress`, { progress_note: progressNote })
}

export function completeTask(id) {
  return client.post(`/tasks/${id}/complete`)
}
