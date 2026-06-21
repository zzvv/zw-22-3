import request from './request.js'

export function listGroomingOrders(params) {
  return request.get('/grooming-orders', { params })
}

export function getGroomingOrder(id) {
  return request.get(`/grooming-orders/${id}`)
}

export function createGroomingOrder(data) {
  return request.post('/grooming-orders', data)
}

export function updateGroomingOrder(id, data) {
  return request.put(`/grooming-orders/${id}`, data)
}

export function startGroomingOrder(id) {
  return request.post(`/grooming-orders/${id}/start`)
}

export function finishGroomingOrder(id) {
  return request.post(`/grooming-orders/${id}/finish`)
}

export function settleGroomingOrder(id, data) {
  return request.post(`/grooming-orders/${id}/settle`, data)
}

export function deleteGroomingOrder(id) {
  return request.delete(`/grooming-orders/${id}`)
}
