import request from './request.js'

export function listGroomingServices(params) {
  return request.get('/grooming-services', { params })
}

export function createGroomingService(data) {
  return request.post('/grooming-services', data)
}

export function updateGroomingService(id, data) {
  return request.put(`/grooming-services/${id}`, data)
}

export function deleteGroomingService(id) {
  return request.delete(`/grooming-services/${id}`)
}
