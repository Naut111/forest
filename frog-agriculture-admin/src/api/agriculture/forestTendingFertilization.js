import request from '@/utils/request'

export function listForestTendingFertilization(query) {
  return request({ url: '/agriculture/forestTendingFertilization/list', method: 'get', params: query })
}

export function getForestTendingFertilization(tendingId) {
  return request({ url: '/agriculture/forestTendingFertilization/' + tendingId, method: 'get' })
}

export function addForestTendingFertilization(data) {
  return request({ url: '/agriculture/forestTendingFertilization', method: 'post', data: data })
}

export function updateForestTendingFertilization(data) {
  return request({ url: '/agriculture/forestTendingFertilization', method: 'put', data: data })
}

export function delForestTendingFertilization(tendingId) {
  return request({ url: '/agriculture/forestTendingFertilization/' + tendingId, method: 'delete' })
}