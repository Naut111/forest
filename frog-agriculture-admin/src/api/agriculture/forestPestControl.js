import request from '@/utils/request'

export function listForestPestControl(query) {
  return request({ url: '/agriculture/forestPestControl/list', method: 'get', params: query })
}

export function getForestPestControl(controlId) {
  return request({ url: '/agriculture/forestPestControl/' + controlId, method: 'get' })
}

export function addForestPestControl(data) {
  return request({ url: '/agriculture/forestPestControl', method: 'post', data: data })
}

export function updateForestPestControl(data) {
  return request({ url: '/agriculture/forestPestControl', method: 'put', data: data })
}

export function delForestPestControl(controlId) {
  return request({ url: '/agriculture/forestPestControl/' + controlId, method: 'delete' })
}