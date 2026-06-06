import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

export function uploadImage(file) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/images/upload', formData)
}

export function searchSimilar(file, topK = 10, threshold = 10) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post(`/search?top_k=${topK}&threshold=${threshold}`, formData)
}

export function getImages(page = 1, pageSize = 20) {
  return api.get('/images', { params: { page, page_size: pageSize } })
}

export function getImage(id) {
  return api.get(`/images/${id}`)
}

export function deleteImage(id) {
  return api.delete(`/images/${id}`)
}

export function getStats() {
  return api.get('/stats')
}

export function getDistribution() {
  return api.get('/stats/distribution')
}

export function getSearchHistory(limit = 20) {
  return api.get('/search/history', { params: { limit } })
}

export default api
