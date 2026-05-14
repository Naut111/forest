import request from '@/utils/request'

export function listForestWeedingBrush(query) {
  return request({ url: '/agriculture/forestWeedingBrush/list', method: 'get', params: query })
}

export function getForestWeedingBrush(weedingId) {
  return request({ url: '/agriculture/forestWeedingBrush/' + weedingId, method: 'get' })
}

export function addForestWeedingBrush(data) {
  return request({ url: '/agriculture/forestWeedingBrush', method: 'post', data: data })
}

export function updateForestWeedingBrush(data) {
  return request({ url: '/agriculture/forestWeedingBrush', method: 'put', data: data })
}

export function delForestWeedingBrush(weedingId) {
  return request({ url: '/agriculture/forestWeedingBrush/' + weedingId, method: 'delete' })
}