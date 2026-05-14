import request from '@/utils/request'

export function listForestPruning(query) {
  return request({ url: '/agriculture/forestPruning/list', method: 'get', params: query })
}

export function getForestPruning(pruningId) {
  return request({ url: '/agriculture/forestPruning/' + pruningId, method: 'get' })
}

export function addForestPruning(data) {
  return request({ url: '/agriculture/forestPruning', method: 'post', data: data })
}

export function updateForestPruning(data) {
  return request({ url: '/agriculture/forestPruning', method: 'put', data: data })
}

export function delForestPruning(pruningId) {
  return request({ url: '/agriculture/forestPruning/' + pruningId, method: 'delete' })
}