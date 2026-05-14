import request from '@/utils/request'

export function listForestTimberScaling(query) {
  return request({ url: '/agriculture/forestTimberScaling/list', method: 'get', params: query })
}

export function getForestTimberScaling(scalingId) {
  return request({ url: '/agriculture/forestTimberScaling/' + scalingId, method: 'get' })
}

export function addForestTimberScaling(data) {
  return request({ url: '/agriculture/forestTimberScaling', method: 'post', data: data })
}

export function updateForestTimberScaling(data) {
  return request({ url: '/agriculture/forestTimberScaling', method: 'put', data: data })
}

export function delForestTimberScaling(scalingId) {
  return request({ url: '/agriculture/forestTimberScaling/' + scalingId, method: 'delete' })
}