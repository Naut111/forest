import request from '@/utils/request'

export function listForestLandClearing(query) {
  return request({ url: '/agriculture/forestLandClearing/list', method: 'get', params: query })
}

export function getForestLandClearing(clearingId) {
  return request({ url: '/agriculture/forestLandClearing/' + clearingId, method: 'get' })
}

export function addForestLandClearing(data) {
  return request({ url: '/agriculture/forestLandClearing', method: 'post', data: data })
}

export function updateForestLandClearing(data) {
  return request({ url: '/agriculture/forestLandClearing', method: 'put', data: data })
}

export function delForestLandClearing(clearingId) {
  return request({ url: '/agriculture/forestLandClearing/' + clearingId, method: 'delete' })
}