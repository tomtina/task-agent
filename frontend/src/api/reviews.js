import client from './client'

export function fetchDailyReview(date) {
  return client.get('/reviews/daily', { params: { target_date: date } })
}

export function fetchWeeklyReview(endDate) {
  return client.get('/reviews/weekly', { params: { end_date: endDate } })
}
