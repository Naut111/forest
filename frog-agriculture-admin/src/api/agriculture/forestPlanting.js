import request from '@/utils/request'

export function listForestPlanting(query) {
  return request({ url: '/agriculture/forestPlanting/list', method: 'get', params: query })
}

export function getForestPlanting(plantingId) {
  return request({ url: '/agriculture/forestPlanting/' + plantingId, method: 'get' })
}

export function addForestPlanting(data) {
  return request({ url: '/agriculture/forestPlanting', method: 'post', data: data })
}

export function updateForestPlanting(data) {
  return request({ url: '/agriculture/forestPlanting', method: 'put', data: data })
}

export function delForestPlanting(plantingId) {
  return request({ url: '/agriculture/forestPlanting/' + plantingId, method: 'delete' })
}