import client from './client'

export function fetchSchedules(params = {}) {
  return client.get('/schedules', { params })
}

export function fetchTodaySchedule() {
  return client.get('/schedules/today')
}

export function findFreeTime(durationMinutes, targetDate) {
  return client.get('/schedules/free-time', { params: { duration_minutes: durationMinutes, target_date: targetDate } })
}
